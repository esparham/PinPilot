"""Optional connection to a single MQTT broker."""

from backend.sql import statement

import asyncio
import json
import logging
import time
from contextlib import closing
from uuid import uuid4

from backend.runtime.mqtt_settings import MqttCredentialError, MqttSettings
from backend.storage.db import connect
from backend.automation.timed_triggers import trigger_config

MQTT_TRIGGER = "__mqtt_message"
MQTT_PUBLISH = "__mqtt_publish"
MQTT_ACTION = {"name": MQTT_PUBLISH, "label": "Publish MQTT message",
               "parameters": [{"name": "topic", "label": "Topic", "type": "text"},
                              {"name": "payload", "label": "Text or JSON payload", "type": "json", "nullable": True}],
               "result": [{"name": "topic", "type": "text"}]}
logger = logging.getLogger(__name__)


def topic_name(topic):
    if not isinstance(topic, str) or not topic or len(topic) > 512 or any(char in topic for char in "#+\x00"):
        raise ValueError("Enter an exact MQTT topic without wildcards")
    return topic


class MqttBridge:
    def __init__(self):
        self.client = None
        self.subscribed = set()
        self.status = "disabled"
        self.error = ""
        self.dispatch = None
        self.loop = None
        self.pending = 0

    def start(self, dispatch, config: MqttSettings):
        if not config.enabled:
            return
        try:
            self.loop = asyncio.get_running_loop()
            self.dispatch = dispatch
            client = create_client(config)

            def notify(callback, *args):
                def deliver():
                    if self.client is client:
                        callback(*args)

                self.loop.call_soon_threadsafe(deliver)

            client.on_connect = lambda _, __, ___, reason, ____: notify(self.connected, reason)
            client.on_disconnect = lambda _, __, ___, reason, ____: notify(self.disconnected, reason)
            client.on_connect_fail = lambda *_: notify(self.disconnected, "Broker unavailable")
            client.on_subscribe = lambda _, __, ___, reasons, ____: notify(self.subscription_result, reasons)

            def on_message(_, __, message):
                if len(message.payload) <= 65536:
                    notify(self.receive, message.topic, message.payload, message.retain)

            client.on_message = on_message
            client.reconnect_delay_set(max_delay=30)
            client.max_queued_messages_set(64)
            host, port, _, _ = config.endpoint
            client.connect_async(host, port, clean_start=True)
            self.client = client
            self.status = "connecting"
            client.loop_start()
        except MqttCredentialError as exc:
            self.status, self.error = "unavailable", str(exc)
        except (ImportError, ValueError, OSError, RuntimeError) as exc:
            self.status = "unavailable"
            self.error = type(exc).__name__
            logger.error("MQTT startup failed: %s", self.error)

    def connected(self, reason):
        if reason.is_failure:
            self.disconnected(reason)
            return
        self.status, self.error = "connected", ""
        self.subscribed.clear()
        self.refresh()

    def disconnected(self, reason):
        if self.client is None:
            return
        self.status, self.error = "disconnected", str(reason)
        self.subscribed.clear()

    def subscription_result(self, reasons):
        if failed := next((reason for reason in reasons if reason.is_failure), None):
            self.error = f"Subscription failed: {failed}"
            logger.warning("%s", self.error)

    def refresh(self):
        if self.status != "connected" or self.client is None:
            return
        from paho.mqtt.subscribeoptions import SubscribeOptions

        with closing(connect()) as db, db:
            rows = db.execute(statement("mqtt_bridge.refresh_select"), (MQTT_TRIGGER,))
            desired = {trigger_config(row)["topic"] for row in rows}
        for topic in self.subscribed - desired:
            if self.client.unsubscribe(topic)[0] == 0:
                self.subscribed.remove(topic)
        for topic in desired - self.subscribed:
            if self.client.subscribe(topic, options=SubscribeOptions(qos=0, noLocal=True, retainAsPublished=True))[0] == 0:
                self.subscribed.add(topic)

    def receive(self, topic, payload, retained):
        if self.pending >= 32 or self.status != "connected":
            return
        with closing(connect()) as db, db:
            rows = [row for row in db.execute(statement("mqtt_bridge.receive_select"), (MQTT_TRIGGER,))
                    if (config := trigger_config(row))["topic"] == topic and (not retained or config.get("retained") is True)]
        if not rows:
            return
        text = payload.decode("utf-8", errors="replace")
        try:
            parsed = json.loads(text, parse_constant=lambda _: None)
        except (ValueError, RecursionError):
            parsed = None
        self.pending += 1

        async def deliver():
            try:
                await self.dispatch(rows, {"topic": topic, "text": text, "json": parsed, "retained": retained}, str(uuid4()), ())
            finally:
                self.pending -= 1

        asyncio.create_task(deliver())

    async def publish(self, parameters, draft):
        topic = topic_name(parameters.get("topic"))
        payload = parameters.get("payload")
        text = payload if isinstance(payload, str) else json.dumps(payload, allow_nan=False)
        if len(text.encode()) > 65536:
            raise ValueError("MQTT payload exceeds 64 KB")
        if not draft:
            if self.status != "connected" or self.client is None:
                raise ValueError("MQTT broker is disconnected")
            try:
                sent = self.client.publish(topic, text, qos=0)
                await asyncio.to_thread(sent.wait_for_publish, 3)
                if not sent.is_published():
                    raise ValueError("MQTT publish timed out")
            except RuntimeError as exc:
                raise ValueError("MQTT publish failed") from exc
        return {"result": {"topic": topic}, "state": {}}

    async def close(self):
        client, self.client = self.client, None
        self.status, self.error = "disabled", ""
        self.subscribed.clear()
        if client is not None:
            client.disconnect()
            await asyncio.to_thread(client.loop_stop)


def create_client(config, *, mqtt_v5=True):
    from paho.mqtt.client import CallbackAPIVersion, Client, MQTTv311, MQTTv5

    client = Client(CallbackAPIVersion.VERSION2, client_id=f"pinpilot-{uuid4().hex[:12]}",
                    protocol=MQTTv5 if mqtt_v5 else MQTTv311)
    if config.username:
        client.username_pw_set(config.username, config.password_value())
    if config.tls:
        client.tls_set()
    return client


def test_connection(config, *, mqtt_v5=True):
    """Wait for CONNACK on a temporary client."""
    from paho.mqtt.client import MQTT_ERR_SUCCESS

    client = create_client(config, mqtt_v5=mqtt_v5)
    result = []
    client.on_connect = lambda _, __, ___, reason, ____: result.append(reason)
    client.connect_timeout = 4
    host, port, _, _ = config.endpoint
    try:
        connect_options = {"clean_start": True} if mqtt_v5 else {}
        client.connect(host, port, keepalive=10, **connect_options)
        before = time.monotonic() + 4
        while not result and time.monotonic() < before:
            if client.loop(timeout=0.2) != MQTT_ERR_SUCCESS:
                break
        if result:
            return str(result[0]) if result[0].is_failure else None
        return "Broker did not acknowledge the connection"
    finally:
        client.disconnect()
