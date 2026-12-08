from pydantic import BaseModel,Field
from typing import Literal
from ipaddress import IPv4Address

class ServerInventory(BaseModel):
    hostname:str=Field(description='name of the server.')
    environment:Literal['PROD','TEST']=Field(description='type of environment.It should be either PROD or TEST only.')
    operating_system:str=Field(description='type of operating system.')
    ip_address:IPv4Address=Field(description='IP address of the server.')
    server_role:str=Field(description='role of the server defined.')
    cpu_cores:int=Field(description='number of cores the server has.')
    memory_gb:float=Field(description='memory of the server in GB. decimal points are allowed.')

class FilesystemInventory(BaseModel):
    mount_point:str=Field(description='path of the mount point for the filesystem.')
    total_size_gb:float=Field(description='total size of the filesystem in GB. decimal points are allowed.')
    used_size_gb:float=Field(description='space used by the filesystem in GB. decimal points are allowed.')
    free_size_gb:float=Field(description='available capacity of the filesystem in GB. decimal points are allowed.')
    filesystem_type:str=Field(description='type of the filesystem.')

