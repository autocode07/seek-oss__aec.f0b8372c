from __future__ import annotations

from typing import TYPE_CHECKING, Dict, Optional, Sequence

import boto3

from aec.util.config import Config
from aec.util.ec2_types import DescribeArgs

if TYPE_CHECKING:
    from mypy_boto3_ec2.type_defs import InstanceTypeDef, VolumeTypeDef


def get_value(instance: InstanceTypeDef | VolumeTypeDef, key: str) -> Optional[str]:
    tag_value = [t["Value"] for t in instance.get("Tags", []) if t["Key"] == key]
    return tag_value[0] if tag_value else None


def describe_running_instances_names(config: Config) -> Dict[str, Optional[str]]:
    # 2x speed up (8 -> 4 secs) compared to listing all names
    return describe_instances_names(config, {"instance-state-name": ["running"]})


def describe_instances_names(config: Config, filters: Optional[Dict[str,
    Sequence[str]]]=None) ->Dict[str, Optional[str]]:
    """List EC2 instance names in the region."""
    ec2 = boto3.client('ec2', region_name=config.region)
    
    # Convert filters to the format expected by boto3
    boto3_filters = []
    if filters:
        for key, values in filters.items():
            boto3_filters.append({
                'Name': key,
                'Values': list(values)
            })
    
    # Describe instances with filters
    if boto3_filters:
        response = ec2.describe_instances(Filters=boto3_filters)
    else:
        response = ec2.describe_instances()
    
    # Extract instance IDs and names
    instances_names = {}
    for reservation in response['Reservations']:
        for instance in reservation['Instances']:
            instance_id = instance['InstanceId']
            name = get_value(instance, 'Name')
            instances_names[instance_id] = name
    
    return instances_names
