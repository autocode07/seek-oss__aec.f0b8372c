from __future__ import annotations

from typing import TYPE_CHECKING, Dict, Optional, Sequence

import boto3

from aec.util.config import Config
from aec.util.ec2_types import DescribeArgs

if TYPE_CHECKING:
    from mypy_boto3_ec2.type_defs import InstanceTypeDef, VolumeTypeDef


def get_value(instance: (InstanceTypeDef | VolumeTypeDef), key: str
    ) ->Optional[str]:
    """TODO: Implement this function"""
    value = instance.get(key)
    if isinstance(value, str):
        return value
    return None


def describe_running_instances_names(config: Config) -> Dict[str, Optional[str]]:
    # 2x speed up (8 -> 4 secs) compared to listing all names
    return describe_instances_names(config, {"instance-state-name": ["running"]})


def describe_instances_names(
    config: Config, filters: Optional[Dict[str, Sequence[str]]] = None
) -> Dict[str, Optional[str]]:
    """List EC2 instance names in the region."""
    ec2_client = boto3.client("ec2", region_name=config.get("region", None))

    kwargs: DescribeArgs = {}
    if filters:
        kwargs["Filters"] = [{"Name": k, "Values": v} for k, v in filters.items()]

    response = ec2_client.describe_instances(**kwargs)

    return {i["InstanceId"]: get_value(i, "Name") for r in response["Reservations"] for i in r["Instances"]}
