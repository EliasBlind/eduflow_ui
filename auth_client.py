import os
import sys

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import grpc
from gen.proto.sso.v1 import sso_pb2, sso_pb2_grpc

class AuthClient:
    def __init__(self, channel: grpc.Channel):
        self.stub = sso_pb2_grpc.AuthStub(channel)

    def register(self, email: str, login: str, password: str, app_id: int = 1):
        req = sso_pb2.RegisterRequest(email=email, login=login, password=password, app_id=app_id)
        return self.stub.Register(req)

    def verify_email(self, email: str, code: str):
        req = sso_pb2.VerifyRequest(email=email, code=code)
        return self.stub.VerifyEmail(req)

    def login(self, login: str, password: str, app_id: int = 1):
        req = sso_pb2.LoginRequest(login=login, password=password, app_id=app_id)
        return self.stub.Login(req)

    def refresh_token(self, refresh_token: str, app_id: int = 1):
        req = sso_pb2.RefreshRequest(refresh_token=refresh_token, app_id=app_id)
        return self.stub.RefreshToken(req)

    def logout(self, refresh_token: str):
        req = sso_pb2.LogoutRequest(refresh_token=refresh_token)
        return self.stub.Logout(req)

    def list_users(self, token: str):
        req = sso_pb2.TokenRequest(token=token)
        return self.stub.ListUsers(req, metadata=(('authorization', f'Bearer {token}'),))

    def set_role(self, token: str, user_id: str, role: str):
        req = sso_pb2.SetRoleRequest(token=token, user_id=user_id, role=role)
        return self.stub.SetRole(req, metadata=(('authorization', f'Bearer {token}'),))