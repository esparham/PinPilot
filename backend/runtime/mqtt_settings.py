"""Configuration for the workflow MQTT connection."""

import json
import os

from pydantic import BaseModel, Field, SecretStr, field_validator, model_validator

from backend.security.credentials import cipher, resolve_credential

SETTING = "workflow_mqtt"


class MqttCredentialError(ValueError):
    """The selected saved password could not be loaded."""


class MqttSettings(BaseModel):
    enabled: bool = False
    host: str = Field(default="", max_length=253)
    port: int | None = Field(default=None, ge=1, le=65535)
    tls: bool = False
    username: str = Field(default="", max_length=512)
    password: SecretStr | None = Field(default=None, max_length=16_384)
    password_credential_id: str | None = Field(default=None, min_length=1, max_length=200)

    @field_validator("host")
    @classmethod
    def validate_host(cls, value):
        value = value.strip()
        if any(char in "/?#@[]" or char.isspace() or ord(char) < 32 for char in value):
            raise ValueError("Enter a hostname or IP address")
        return value

    @model_validator(mode="after")
    def validate_connection(self):
        if self.enabled and not self.host:
            raise ValueError("Enter an MQTT broker host")
        if self.password_credential_id and not self.username:
            raise ValueError("Enter a username for the saved MQTT password")
        if self.password_credential_id and self.password and self.password.get_secret_value():
            raise ValueError("Choose either a saved credential or a directly entered password")
        return self

    @property
    def endpoint(self):
        return self.host, self.port or (8883 if self.tls else 1883), self.tls, self.username

    def password_value(self):
        if self.password_credential_id:
            try:
                return resolve_credential(self.password_credential_id)
            except ValueError as exc:
                raise MqttCredentialError(str(exc)) from None
            except OSError:
                raise MqttCredentialError("Saved credential could not be loaded.") from None
        return self.password.get_secret_value() if self.password else None


def host_settings():
    host = os.getenv("PINPILOT_MQTT_HOST", "")
    if not host:
        return MqttSettings()
    return MqttSettings(
        enabled=True, host=host, port=os.getenv("PINPILOT_MQTT_PORT"),
        tls=os.getenv("PINPILOT_MQTT_TLS") == "1", username=os.getenv("PINPILOT_MQTT_USERNAME", ""),
        password=os.getenv("PINPILOT_MQTT_PASSWORD"),
    )


def stored_settings(raw):
    data = json.loads(raw)
    if encrypted := data.pop("encrypted_password", None):
        data["password"] = cipher().decrypt(encrypted.encode()).decode()
    return MqttSettings.model_validate(data)


def encode_settings(config):
    data = config.model_dump(exclude={"password"})
    if not config.password_credential_id and config.password and (password := config.password.get_secret_value()):
        data["encrypted_password"] = cipher().encrypt(password.encode()).decode()
    return json.dumps(data)
