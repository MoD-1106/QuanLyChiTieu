"""Cây lỗi của ứng dụng; mã lỗi và mã thoát theo contracts/cli.md."""


class AppError(Exception):
    code = "APP_ERROR"
    exit_code = 1

    def __init__(self, message, code=None, exit_code=None):
        super().__init__(message)
        self.message = message
        if code is not None:
            self.code = code
        if exit_code is not None:
            self.exit_code = exit_code

    def to_dict(self):
        return {"code": self.code, "message": self.message}


class InvalidAmountError(AppError):
    code = "INVALID_AMOUNT"
    exit_code = 1


class InvalidCategoryError(AppError):
    code = "INVALID_CATEGORY"
    exit_code = 1


class UsageError(AppError):
    code = "USAGE_ERROR"
    exit_code = 2


class DataFileCorruptError(AppError):
    code = "DATA_FILE_CORRUPT"
    exit_code = 3


class DataFileIOError(AppError):
    code = "DATA_FILE_IO"
    exit_code = 3
