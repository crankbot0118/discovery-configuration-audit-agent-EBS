from pydantic import BaseModel,Field
from typing import Literal
from ipaddress import IPv4Address
from typing_extensions import TypedDict, Annotated

# ---------------------------------------------------------------------------
# Pydantic inventory models
#
# These models describe one mock Oracle E-Business Suite environment from
# sample_data.json (PROD or TEST). Field descriptions are what a structured-
# output model sees, so they state what each value means and which values
# are allowed. Nested models mirror the JSON sections so discovery results
# can be validated instead of left as free-form text.
# ---------------------------------------------------------------------------

# Host facts for one application server: identity, OS, address, role, and
# capacity. Maps to the "server" object. The environment name (PROD/TEST)
# is not stored here; it belongs on EnvironmentInventory.
class ServerInventory(BaseModel):
    hostname:str=Field(description='name of the server.')
    operating_system:str=Field(description='type of operating system.')
    ip_address:IPv4Address=Field(description='IP address of the server.')
    server_role:str=Field(description='role of the server defined.')
    cpu_cores:int=Field(description='number of cores the server has.')
    memory_gb:float=Field(description='memory of the server in GB. decimal points are allowed.')

# One mounted filesystem: path, capacity, usage, and type. An environment
# has several of these, so EnvironmentInventory holds a list of this model.
# Sizes are in GB and may be fractional. Maps to one item in "filesystems".
class FilesystemInventory(BaseModel):
    mount_point:str=Field(description='path of the mount point for the filesystem.')
    total_size_gb:float=Field(description='total size of the filesystem in GB. decimal points are allowed.')
    used_size_gb:float=Field(description='space used by the filesystem in GB. decimal points are allowed.')
    free_size_gb:float=Field(description='available capacity of the filesystem in GB. decimal points are allowed.')
    filesystem_type:str=Field(description='type of the filesystem.')

# Oracle Database home and instance identity for the environment. Maps to
# the "oracle" object. listener_port defaults to 1521 and must be a valid
# TCP port (1-65535).
class OracleInventory(BaseModel):
    oracle_home:str=Field(description='path of $ORACLE_HOME location.')
    oracle_version:str=Field(description='version number of database')
    database_name:str=Field(description='set db name of the server')
    sid:str=Field(description='oracle system identifier that identifies an oracle database instance.')
    listener_port:int=Field(description='port on which database is listening on',default=1521,le=65535,ge=1)

# Oracle E-Business Suite application-tier layout. Maps to the "ebs" object.
# edition is restricted to the dual file system currently in use: RUN (the
# live file system) or PATCH (the file system that receives patches).
class EBSInventory(BaseModel):
    ebs_version:str=Field(description='version number of EBS')
    application_top:str=Field(description='path of $APPL_TOP')
    common_top:str=Field(description='path of $COMMON_TOP')
    run_file_system:str=Field(description='path of RUN fs')
    patch_file_system:str=Field(description='path of PATCH fs')
    edition:Literal['RUN','PATCH']=Field(description='edition of the filesystem. can be RUN or PATCH')

# One complete environment, either PROD or TEST. Combines the section models
# above so discovery, validation, and PROD/TEST comparison share one schema.
# This is not a new key in sample_data.json; its fields correspond to the
# existing top-level sections of a single environment.
class EnvironmentInventory(BaseModel):
    environment:Literal['PROD','TEST']=Field(description='type of environment.It should be either PROD or TEST only.')
    server:ServerInventory=Field(description='nested class including server inventory details')
    filesystem:list[FilesystemInventory]=Field(description='nested class including filesystem inventory details')
    oracle:OracleInventory=Field(description='nested class including oracle inventory details')
    ebs:EBSInventory=Field(description='nested class including ebs inventory details')


# ---------------------------------------------------------------------------
# TypedDict shape (learning exercise)
#
# ServerDiscoveryResult describes the keys and value types of a plain dict
# for server discovery. Annotated attaches a short note to each key.
# It does not replace ServerInventory: Pydantic still validates inventory
# data. TypedDict only documents the expected dictionary structure.
# ---------------------------------------------------------------------------
class ServerDiscoveryResult(TypedDict):
    hostname:Annotated[str,'hostname of the server.']
    operating_system:Annotated[str,'operating system of the server.']
    ip_address:Annotated[IPv4Address,'ip address of the server.']
    cpu_cores:Annotated[int,'number of cores of CPU.']
    memory_gb:Annotated[float,'size of the memory in GB. decimal points are allowed.']
