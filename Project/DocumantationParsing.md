# Jarvis CD System - Parsed Documentation

## Table of Contents

1. [Custom Repos](#custom-repos)
2. [Package Development](#package-development)
3. [Program Execution System](#program-execution-system)
4. [Built-in Utilities](#built-in-utilities)
5. [Pipeline Scripts](#pipeline-scripts)
6. [Pipeline Tests (Grid Search)](#pipeline-tests-grid-search)
7. [Scheduler Integration](#scheduler-integration)
8. [API Reference](#api-reference)

---

## Custom Repos

### Overview

System for building packages and pipeline scripts in Jarvis with custom organizational repositories.

### Repository Structure

```
my_org_name
└── my_org_name
    └── orangefs
        └── package.py
```

### Core Commands

- **Register repo**: `jarvis repo add /path/to/my_org_name`
- **Create packages**: `jarvis repo create [name] [pkg_class]`
- **Promote repo**: `jarvis repo promote [repo_name]`
- **Remove repo**: `jarvis repo remove [repo_name]`

### Package Classes

- `service`: Long-running services
- `app`: Self-terminating applications
- `interceptor`: Environment modification packages

### Examples

```bash
# Create different package types
jarvis repo create hermes service
jarvis repo create hermes_mpiio interceptor
jarvis repo create gray_scott app

# Create example pipeline
jarvis ppl create test
jarvis ppl append hermes
jarvis ppl append hermes_mpiio
jarvis ppl append gray_scott
```

---

## Package Development

### Base Package Class

#### Core Variables

```python
class Pkg:
    def __init__(self):
        self.pkg_dir = '...'      # Package directory location
        self.shared_dir = '...'   # Cross-node shared directory
        self.private_dir = '...'  # Node-specific directory
        self.env = {}            # Pipeline environment variables
        self.mod_env = {}        # Modified environment (includes LD_PRELOAD)
        self.config = {}         # Package-specific configuration
        self.global_id = '...'   # Globally unique ID (pipeline_id.pkg_id)
        self.pkg_id = '...'      # Package ID within pipeline
        self.jarvis = None       # Jarvis configuration manager
```

#### Key Properties

- **pkg_dir**: Location of package Python file
- **shared_dir**: Shared filesystem directory across all nodes
- **private_dir**: Node-specific directory with different content per node
- **env**: Global pipeline environment dictionary
- **mod_env**: Environment copy including interception variables
- **config**: Package-specific variables from `{pkg_dir}/{pkg_id}.yaml`
- **jarvis.hostfile**: Set of all hosts that Jarvis has access to
- **jarvis.resource_graph**: Storage and networking information

#### Environment Modification Methods

```python
self.track_env(env_track_dict)    # Track environment changes
self.prepend_env(env_name, val)   # Prepend to environment variable
self.setenv(env_name, val)        # Set environment variable
```

### Services and Applications Interface

#### Required Methods

##### `_init()`

Initialize global variables and set defaults to None.

```python
def _init(self):
    self.gray_scott_path = None
```

##### `_configure_menu()`

Define CLI configuration options:

```python
def _configure_menu(self):
    return [
        {
            'name': 'port',
            'msg': 'The port to listen for data on',
            'type': int,
            'default': 8080
        },
        {
            'name': 'api',
            'msg': 'The I/O api to use',
            'type': str,
            'choices': ['posix', 'mpiio', 'hdf5'],
            'default': 'posix',
        }
    ]
```

##### `configure(**kwargs)`

Convert Jarvis configuration to application-specific config:

```python
def configure(self, **kwargs):
    self.update_config(kwargs, rebuild=False)
    hermes_server_conf = {'port': self.config['port']}
    YamlFile(f'{self.shared_dir}/hermes_server_yaml').save(hermes_server_conf)
```

##### `start()`

Execute the program:

```python
def start(self):
    self.daemon_pkg = Exec('hermes_daemon',
                          PsshExecInfo(hostfile=self.jarvis.hostfile,
                                     env=self.env,
                                     exec_async=True))
    time.sleep(self.config['sleep'])
```

##### `stop()`

Terminate the program (mainly for services):

```python
def stop(self):
    Exec('finalize_hermes',
         PsshExecInfo(hostfile=self.jarvis.hostfile, env=self.env))
    if self.daemon_pkg is not None:
        self.daemon_pkg.wait()
```

##### `kill()`

Forcibly terminate program:

```python
def kill(self):
    Kill('hermes_daemon',
         PsshExecInfo(hostfile=self.jarvis.hostfile, env=self.env))
```

##### `clean()`

Remove all intermediate data produced by pipeline.

##### `status()`

Check if service is running (services only).

### Interceptors Interface

#### Required Methods

- `_init()`: Same as services/applications
- `_configure_menu()`: Same as services/applications
- `configure()`: Focus on environment modification
- `modify_env()`: Modify environment variables

#### Example Interceptor

```python
def configure(self, **kwargs):
    self.update_config(kwargs, rebuild=False)
    self.config['HERMES_MPIIO'] = self.find_library('hermes_mpiio')
    if self.config['HERMES_MPIIO'] is None:
        raise Exception('Could not find hermes_mpiio')

def modify_env(self):
    self.prepend_env('LD_PRELOAD', self.config['HERMES_MPIIO'])
```

---

## Program Execution System

### Exec Class

Core execution wrapper supporting multiple protocols:

```python
from jarvis_util.shell.exec import Exec
Exec(cmd, exec_info)  # Full syntax
Exec(cmd)             # Local execution shorthand
```

### Execution Types

- **LOCAL**: Subprocess execution
- **SSH**: Remote SSH execution
- **PSSH**: Parallel SSH across multiple hosts
- **MPI**: Message Passing Interface execution

### ExecInfo Parameters

```python
ExecInfo(exec_type=ExecType.LOCAL, nprocs=None, ppn=None,
         user=None, pkey=None, port=None, hostfile=None, env=None,
         sleep_ms=0, sudo=False, cwd=None, hosts=None,
         collect_output=None, pipe_stdout=None, pipe_stderr=None,
         hide_output=None, exec_async=False, stdin=None)
```

#### Output Management Options

- `collect_output`: Store output in Python buffer
- `pipe_stdout`: Redirect stdout to file
- `pipe_stderr`: Redirect stderr to file
- `hide_output`: Suppress terminal output
- `exec_async`: Enable asynchronous execution

### Execution Examples

#### Local Execution

```python
from jarvis_util.shell.local_exec import LocalExecInfo

# Simple local execution
node = Exec('echo hello')

# With output collection
node = Exec('echo hello', LocalExecInfo(collect_output=True))

# Collect but hide terminal output
node = Exec('echo hello', LocalExecInfo(collect_output=True, hide_output=True))

# Asynchronous execution
node = Exec('long_running_command', LocalExecInfo(exec_async=True))
node.wait()
```

#### SSH Execution

```python
from jarvis_util.shell.ssh_exec import SshExecInfo
node = Exec('hostname', SshExecInfo(hosts='localhost'))
```

#### Parallel SSH

```python
from jarvis_util.shell.pssh_exec import PsshExecInfo
node = Exec('hostname', PsshExecInfo(hostfile="/tmp/hostfile.txt"))
```

#### MPI Execution

```python
from jarvis_util.shell.mpi_exec import MpiExecInfo

# Local MPI execution
node = Exec('hostname', MpiExecInfo(hostfile=None, nprocs=24, ppn=None))

# Multi-node MPI execution
node = Exec('hostname', MpiExecInfo(hostfile="/tmp/hostfile.txt",
                                   nprocs=4, ppn=1))
```

---

## Built-in Utilities

### Filesystem Operations

```python
from jarvis_util.shell.filesystem import Mkdir, Rm

# Create directories
Mkdir(['path1', 'path2'])  # Create multiple directories
Mkdir('path3')             # Create single directory

# Remove directories
Rm(['path1', 'path2'])     # Remove multiple directories
Rm('path3')                # Remove single directory
```

### Process Management

```python
from jarvis_util.shell.process import Kill
Kill('hermes')  # Kill all processes matching pattern
```

---

## Pipeline Scripts

### Execution Commands

```bash
# Load and run separately
jarvis ppl load yaml /path/to/my_pipeline.yaml
jarvis ppl run

# Load and run combined
jarvis ppl run yaml /path/to/my_pipeline.yaml

# Update pipeline
jarvis ppl update yaml
```

### Pipeline Script Structure

```yaml
name: chimaera_unit_ipc # Pipeline name
env: chimaera # Named environment to load
pkgs: # Package configurations
  - pkg_type: chimaera_run
    pkg_name: chimaera_run
    sleep: 10
    do_dbg: true
    dbg_port: 4000
  - pkg_type: chimaera_unit_tests
    pkg_name: chimaera_unit_tests
    TEST_CASE: TestBdevIo
    do_dbg: true
    dbg_port: 4001
```

### Pipeline Elements

- **name**: Pipeline identifier for Jarvis references
- **env**: Named environment file to load automatically
- **pkgs**: List of packages with their configuration parameters

---

## Pipeline Tests (Grid Search)

### Test Configuration Structure

```yaml
config: # Base pipeline configuration
  name: mm_kmeans_spark
  env: mega_mmap
  pkgs:
    - pkg_type: spark_cluster
      pkg_name: spark_cluster
      num_nodes: 1
    - pkg_type: mm_kmeans_df
      pkg_name: mm_kmeans_df
      window_size: 4g
      df_size: 4g

vars: # Variable definitions
  mm_kmeans_df.window_size: [16m, 64m, 128m, 1g, 2g, 4g]
  mm_kmeans_df.df_size: [16m, 64m, 128m, 1g, 2g, 4g]
  spark_cluster.num_nodes: [4]

loop: # Loop structure
  - [mm_kmeans_df.window_size, mm_kmeans_df.df_size]
  - [spark_cluster.num_nodes]

repeat: 1 # Repetitions per experiment
output: "${SHARED_DIR}/output_multi" # Results directory
```

### Loop Logic

The loop structure creates nested iterations:

```python
# Equivalent Python pseudocode
for window_size, df_size in zip(window_size_values, df_size_values):
    for num_nodes in num_nodes_values:
        # Run experiment with these parameters
```

### Custom Statistics

```python
def _get_stat(self, stat_dict):
    output = self.exec.stdout['localhost']
    if 'throughput(ops/sec)' in output:
        throughput = re.search(r'throughput\(ops\/sec\): ([0-9.]+)', output).group(1)
        stat_dict[f'{self.pkg_id}.throughput'] = throughput
    stat_dict[f'{self.pkg_id}.runtime'] = self.start_time
```

---

## Scheduler Integration

### Slurm Integration

```bash
#!/bin/bash
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=4
#SBATCH --partition=cpu
#SBATCH --job-name=myjobtest
#SBATCH --time=00:15:00

spack load iowarp
JARVIS_FIRST=$(jarvis sched hostfile build +slurm_host)
if [ "$JARVIS_FIRST" -eq 0 ]; then
    exit 0
fi
echo "On first node!!!"
# Additional jarvis commands here
```

### PBS Integration

```bash
spack load iowarp
JARVIS_FIRST=$(jarvis sched hostfile build +pbs_host)
if [ "$JARVIS_FIRST" -eq 0 ]; then
    exit 0
fi
echo "On first node!!!"
# Additional jarvis commands here
```

---

## API Reference

### Environment Variables

#### Global Environment Access

- `${SHARED_DIR}`: Pipeline shared directory
- `${PRIVATE_DIR}`: Pipeline private directory
- `${CONFIG_DIR}`: Pipeline configuration directory

#### Environment Viewing

```bash
# View current pipeline environment
cat `jarvis path`/env.yaml
```

### Core Classes and Methods

#### Package Base Class Methods

```python
# Configuration
self.update_config(kwargs, rebuild=False)
self.find_library('library_name')

# Environment manipulation
self.track_env(env_track_dict)
self.prepend_env(env_name, val)
self.setenv(env_name, val)
```

#### Execution Classes

```python
from jarvis_util.shell.exec import Exec
from jarvis_util.shell.local_exec import LocalExecInfo
from jarvis_util.shell.ssh_exec import SshExecInfo
from jarvis_util.shell.pssh_exec import PsshExecInfo
from jarvis_util.shell.mpi_exec import MpiExecInfo
```

#### Utility Classes

```python
from jarvis_util.shell.filesystem import Mkdir, Rm
from jarvis_util.shell.process import Kill
from jarvis_util import YamlFile
```

### Configuration Menu Parameters

```python
{
    'name': 'parameter_name',      # Parameter identifier
    'msg': 'Description text',     # Help message
    'type': int,                   # Data type (int, str, bool)
    'default': 8080,               # Default value
    'choices': ['opt1', 'opt2'],   # Valid options (optional)
    'aliases': ['alt_name']        # Alternative names (optional)
}
```

### ExecType Enumeration

- `ExecType.LOCAL`: Local subprocess execution
- `ExecType.SSH`: Remote SSH execution
- `ExecType.PSSH`: Parallel SSH execution
- `ExecType.MPI`: MPI parallel execution

---

## Complete Example: IOR Package

```python
from jarvis_cd.basic.pkg import Application
from jarvis_util import *
import os

class Ior(Application):
    def _init(self):
        pass

    def _configure_menu(self):
        return [
            {
                'name': 'write',
                'msg': 'Perform a write workload',
                'type': bool,
                'default': True,
            },
            {
                'name': 'api',
                'msg': 'The I/O api to use',
                'type': str,
                'choices': ['posix', 'mpiio', 'hdf5'],
                'default': 'posix',
            },
            {
                'name': 'nprocs',
                'msg': 'Number of processes',
                'type': int,
                'default': 1,
            }
        ]

    def _configure(self, **kwargs):
        self.config['api'] = self.config['api'].upper()

    def start(self):
        cmd = [
            'ior',
            '-k',
            f'-b {self.config["block"]}',
            f'-t {self.config["xfer"]}',
            f'-a {self.config["api"]}',
            f'-o {self.config["out"]}',
        ]

        if self.config['write']:
            cmd.append('-w')

        Exec(' '.join(cmd),
             MpiExecInfo(env=self.mod_env,
                         hostfile=self.jarvis.hostfile,
                         nprocs=self.config['nprocs'],
                         ppn=self.config['ppn']))

    def clean(self):
        Rm(self.config['out'] + '*',
           PsshExecInfo(env=self.env,
                        hostfile=self.jarvis.hostfile))

    def _get_stat(self, stat_dict):
        stat_dict[f'{self.pkg_id}.runtime'] = self.start_time
```
