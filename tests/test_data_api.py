import boto3
import pytest
from botocore import UNSIGNED
from botocore.config import Config
from botocore.stub import Stubber

from mattinale.data_api import RdsDataApi
from mattinale.ports import DatabaseResuming

CLUSTER = "arn:aws:rds:eu-central-1:123456789012:cluster:news"
SECRET = "arn:aws:secretsmanager:eu-central-1:123456789012:secret:rds-db"
TARGET = {"resourceArn": CLUSTER, "secretArn": SECRET}


@pytest.fixture
def client():
    return boto3.client(
        "rds-data",
        region_name="eu-central-1",
        config=Config(signature_version=UNSIGNED),
    )


def api(client) -> RdsDataApi:
    return RdsDataApi(
        client, cluster_arn=CLUSTER, secret_arn=SECRET, database="newsletter"
    )


def test_execute_sends_typed_parameters_and_decodes_records(client):
    with Stubber(client) as stub:
        stub.add_response(
            "execute_statement",
            {"records": [[{"longValue": 1}, {"stringValue": "a"}, {"isNull": True}]]},
            {
                **TARGET,
                "database": "newsletter",
                "sql": "SELECT :version, :name",
                "parameters": [
                    {"name": "version", "value": {"longValue": 1}},
                    {"name": "name", "value": {"stringValue": "a"}},
                ],
                "transactionId": "tx-1",
            },
        )

        rows = api(client).execute(
            "SELECT :version, :name", {"version": 1, "name": "a"}, transaction_id="tx-1"
        )

    assert rows == [[1, "a", None]]


def test_transaction_lifecycle(client):
    with Stubber(client) as stub:
        stub.add_response(
            "begin_transaction",
            {"transactionId": "tx-1"},
            {**TARGET, "database": "newsletter"},
        )
        stub.add_response("commit_transaction", {}, {**TARGET, "transactionId": "tx-1"})
        stub.add_response(
            "rollback_transaction", {}, {**TARGET, "transactionId": "tx-1"}
        )

        data_api = api(client)
        assert data_api.begin() == "tx-1"
        data_api.commit("tx-1")
        data_api.rollback("tx-1")


def test_translates_resuming_database(client):
    with Stubber(client) as stub:
        stub.add_client_error("execute_statement", "DatabaseResumingException")

        with pytest.raises(DatabaseResuming):
            api(client).execute("SELECT 1")
