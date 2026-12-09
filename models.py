from pydantic import BaseModel,Field
from typing import Literal
from ipaddress import IPv4Address

class ServerInventory(BaseModel):
    hostname:str=Field(description='name of the server.')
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

class OracleInventory(BaseModel):
    oracle_home:str=Field(description='path of $ORACLE_HOME location.')
    oracle_version:str=Field(description='version number of database')
    database_name:str=Field(description='set db name of the server')
    sid:str=Field(description='oracle system identifier that identifies an oracle database instance.')
    listener_port:int=Field(description='port on which database is listening on',default=1521,le=65535,ge=1)

class EBSInventory(BaseModel):
    ebs_version:str=Field(description='version number of EBS')
    application_top:str=Field(description='path of $APPL_TOP')
    common_top:str=Field(description='path of $COMMON_TOP')
    run_file_system:str=Field(description='path of RUN fs')
    patch_file_system:str=Field(description='path of PATCH fs')
    edition:Literal['RUN','PATCH']=Field(description='edition of the filesystem. can be RUN or PATCH')

class EnvironmentInventory(BaseModel):
