from Src.Core.validator import validator


class event_dto:
    """DTO события для логирования.

    Поля:
        - event_type: тип события (из event_type)
        - source:     источник (имя класса/сервиса)
        - action:     действие (create/update/delete/...)
        - message:    человекочитаемое описание
        - data:       произвольный словарь с деталями (id, file, ...)
    """

    __event_type: str = ""
    __source: str = ""
    __action: str = ""
    __message: str = ""
    __data: dict = None

    def __init__(
        self,
        event_type: str = "",
        source: str = "",
        action: str = "",
        message: str = "",
        data: dict | None = None,
    ) -> None:
        self.event_type = event_type
        self.source = source
        self.action = action
        self.message = message
        self.data = data if data is not None else {}

    @property
    def event_type(self) -> str:
        return self.__event_type

    @event_type.setter
    def event_type(self, value: str) -> None:
        validator.validate(value, str, 255)
        self.__event_type = value.strip()

    @property
    def source(self) -> str:
        return self.__source

    @source.setter
    def source(self, value: str) -> None:
        validator.validate(value, str, 255)
        self.__source = value.strip()

    @property
    def action(self) -> str:
        return self.__action

    @action.setter
    def action(self, value: str) -> None:
        validator.validate(value, str, 255)
        self.__action = value.strip()

    @property
    def message(self) -> str:
        return self.__message

    @message.setter
    def message(self, value: str) -> None:
        if value:
            validator.validate(value, str, 1000)
        self.__message = value.strip() if value else ""

    @property
    def data(self) -> dict:
        return dict(self.__data)

    @data.setter
    def data(self, value: dict) -> None:
        validator.validate(value, dict)
        self.__data = dict(value)

    def to_dict(self) -> dict:
        """Сериализация для логирования."""
        return {
            "event_type": self.event_type,
            "source": self.source,
            "action": self.action,
            "message": self.message,
            "data": self.data,
        }
