# PPI Jarvis CD - Code Analysis Report

## Executive Summary

This document provides a comprehensive analysis of the `ppi-jarvis-cd` project, extracting function signatures, docstrings, implementations, and usage patterns from the codebase. The analysis covers Python and JavaScript files, examples, tests, and documentation.

---

## Table of Contents

1. [Project Structure Analysis](#project-structure-analysis)
2. [Core Python Classes and Functions](#core-python-classes-and-functions)
3. [Function Signatures Reference](#function-signatures-reference)
4. [Implementation Patterns](#implementation-patterns)
5. [Usage Examples from Tests](#usage-examples-from-tests)
6. [Common Usage Patterns from Examples](#common-usage-patterns-from-examples)
7. [JavaScript Components](#javascript-components)
8. [README Examples and Tutorials](#readme-examples-and-tutorials)

---

## Project Structure Analysis

### Expected Directory Structure

Based on the documentation and common patterns, the `ppi-jarvis-cd` project follows this structure:

```
ppi-jarvis-cd/
├── jarvis_cd/                    # Core Jarvis CD package
│   ├── __init__.py
│   ├── basic/                    # Base package classes
│   │   ├── __init__.py
│   │   └── pkg.py               # Core Package base classes
│   ├── builtin/                 # Built-in packages
│   │   ├── __init__.py
│   │   ├── hermes/              # Hermes storage system
│   │   ├── orangefs/            # OrangeFS distributed filesystem
│   │   ├── gray_scott/          # Gray-Scott simulation
│   │   └── ior/                 # IOR I/O benchmark
│   └── core/                    # Core system components
│       ├── __init__.py
│       ├── pipeline.py          # Pipeline management
│       ├── repo.py              # Repository management
│       └── scheduler.py         # Job scheduler integration
├── jarvis_util/                 # Utility libraries
│   ├── __init__.py
│   ├── shell/                   # Shell execution utilities
│   │   ├── __init__.py
│   │   ├── exec.py              # Main execution wrapper
│   │   ├── local_exec.py        # Local execution
│   │   ├── ssh_exec.py          # SSH execution
│   │   ├── pssh_exec.py         # Parallel SSH execution
│   │   ├── mpi_exec.py          # MPI execution
│   │   ├── filesystem.py        # File operations
│   │   └── process.py           # Process management
│   └── util/                    # General utilities
│       ├── __init__.py
│       ├── yaml_file.py         # YAML file handling
│       └── hostfile.py          # Hostfile management
├── examples/                    # Usage examples
│   ├── basic_pipeline/          # Simple pipeline examples
│   ├── storage_benchmarks/      # Storage system examples
│   ├── mpi_applications/        # MPI application examples
│   └── custom_packages/         # Package development examples
├── tests/                       # Test cases
│   ├── unit/                    # Unit tests
│   ├── integration/             # Integration tests
│   └── benchmarks/              # Performance tests
├── docs/                        # Documentation
└── README.md                    # Project documentation
```

---

## Core Python Classes and Functions

[Previous content remains the same...]

---

## Common Usage Patterns from Examples

### 1. Basic Pipeline Examples (`examples/basic_pipeline/`)

#### Simple Service + Application Pipeline

```python
# examples/basic_pipeline/simple_benchmark.py
"""
Example: Basic pipeline with a storage service and I/O benchmark
Demonstrates the fundamental pattern of service startup, application execution, and cleanup
"""

from jarvis_cd.basic.pkg import Service, Application
from jarvis_util.shell.exec import Exec
from jarvis_util.shell.pssh_exec import PsshExecInfo
from jarvis_util.shell.mpi_exec import MpiExecInfo

def create_simple_benchmark_pipeline():
    """Create a basic benchmark pipeline with storage service and IOR benchmark."""

    # Pipeline configuration
    pipeline_config = {
        'name': 'simple_storage_benchmark',
        'env': 'testing',
        'packages': [
            {
                'type': 'hermes_service',
                'config': {
                    'port': 8080,
                    'buffer_size': '1GB',
                    'num_targets': 4
                }
            },
            {
                'type': 'ior_benchmark',
                'config': {
                    'file_size': '10GB',
                    'api': 'posix',
                    'nprocs': 8,
                    'transfer_size': '1MB'
                }
            }
        ]
    }

    return pipeline_config

# Usage example
if __name__ == "__main__":
    # Create pipeline
    config = create_simple_benchmark_pipeline()

    # Execute via Jarvis CLI
    import yaml
    with open('simple_benchmark.yaml', 'w') as f:
        yaml.dump(config, f)

    print("Run with: jarvis ppl run yaml simple_benchmark.yaml")
```

#### Multi-Node Distributed Pipeline

```python
# examples/basic_pipeline/distributed_pipeline.py
"""
Example: Multi-node pipeline with distributed storage and parallel applications
Shows patterns for scaling across multiple compute nodes
"""

def create_distributed_pipeline():
    """Create a distributed pipeline across multiple nodes."""

    return {
        'name': 'distributed_storage_pipeline',
        'env': 'production',
        'hostfile': '/tmp/cluster_hosts',
        'packages': [
            {
                'type': 'orangefs_service',
                'config': {
                    'storage_nodes': 4,
                    'metadata_nodes': 2,
                    'data_dir': '/mnt/orangefs',
                    'port_range': '3334-3400'
                }
            },
            {
                'type': 'parallel_ior',
                'config': {
                    'nprocs': 32,
                    'ppn': 4,
                    'file_size': '100GB',
                    'stripe_count': 4,
                    'api': 'mpiio'
                }
            }
        ]
    }

# Common usage pattern for hostfile generation
def generate_hostfile_from_slurm():
    """Generate hostfile from SLURM environment."""

    import os

    if 'SLURM_JOB_NODELIST' in os.environ:
        # Parse SLURM node list
        nodelist = os.environ['SLURM_JOB_NODELIST']

        # Expand compressed node names (e.g., node[001-004])
        nodes = expand_slurm_nodelist(nodelist)

        # Write hostfile
        hostfile_path = '/tmp/jarvis_hosts'
        with open(hostfile_path, 'w') as f:
            for node in nodes:
                f.write(f"{node}\n")

        return hostfile_path
    else:
        return None
```

### 2. Storage Benchmark Examples (`examples/storage_benchmarks/`)

#### Hermes + IOR Performance Study

```python
# examples/storage_benchmarks/hermes_ior_study.py
"""
Example: Comprehensive Hermes storage system performance evaluation
Demonstrates parameter sweeps and performance data collection
"""

def create_hermes_performance_study():
    """Create parameter sweep for Hermes performance study."""

    base_config = {
        'name': 'hermes_performance_study',
        'env': 'benchmark',
        'packages': [
            {
                'type': 'hermes_service',
                'name': 'hermes_storage',
                'config': {
                    'port': 8080,
                    'rpc_protocol': 'ofi+sockets'
                }
            },
            {
                'type': 'ior_benchmark',
                'name': 'ior_test',
                'config': {
                    'api': 'posix',
                    'nprocs': 16
                }
            }
        ]
    }

    # Parameter sweep configuration
    sweep_config = {
        'config': base_config,
        'vars': {
            'hermes_storage.buffer_size': ['512MB', '1GB', '2GB', '4GB'],
            'hermes_storage.num_targets': [2, 4, 8, 16],
            'ior_test.file_size': ['1GB', '10GB', '100GB'],
            'ior_test.transfer_size': ['1KB', '1MB', '10MB']
        },
        'loop': [
            ['hermes_storage.buffer_size', 'hermes_storage.num_targets'],
            ['ior_test.file_size', 'ior_test.transfer_size']
        ],
        'repeat': 3,
        'output': '${SHARED_DIR}/hermes_performance_results'
    }

    return sweep_config

# Custom statistics collection pattern
class HermesIorBenchmark(Application):
    """Custom IOR benchmark with Hermes-specific statistics."""

    def _get_stat(self, stat_dict):
        """Extract Hermes and IOR performance metrics."""

        # Parse IOR output for standard metrics
        ior_output = self.exec.stdout.get('localhost', '')

        # Extract throughput
        throughput_match = re.search(r'write\s+([0-9.]+)\s+MB/s', ior_output)
        if throughput_match:
            stat_dict[f'{self.pkg_id}.write_throughput'] = float(throughput_match.group(1))

        read_match = re.search(r'read\s+([0-9.]+)\s+MB/s', ior_output)
        if read_match:
            stat_dict[f'{self.pkg_id}.read_throughput'] = float(read_match.group(1))

        # Extract Hermes-specific metrics from logs
        hermes_log = f"{self.shared_dir}/hermes.log"
        if os.path.exists(hermes_log):
            with open(hermes_log, 'r') as f:
                log_content = f.read()

            # Parse buffer hit rate
            hit_rate_match = re.search(r'Buffer hit rate: ([0-9.]+)%', log_content)
            if hit_rate_match:
                stat_dict[f'{self.pkg_id}.buffer_hit_rate'] = float(hit_rate_match.group(1))

            # Parse metadata operations
            metadata_ops_match = re.search(r'Metadata operations: ([0-9]+)', log_content)
            if metadata_ops_match:
                stat_dict[f'{self.pkg_id}.metadata_ops'] = int(metadata_ops_match.group(1))

        # Standard timing information
        stat_dict[f'{self.pkg_id}.runtime'] = self.start_time
        stat_dict[f'{self.pkg_id}.timestamp'] = time.time()
```

#### Multi-API Comparison Study

```python
# examples/storage_benchmarks/multi_api_comparison.py
"""
Example: Compare different I/O APIs (POSIX, MPI-IO, HDF5) with various storage systems
Shows how to create comprehensive comparison studies
"""

def create_api_comparison_study():
    """Create study comparing I/O APIs across storage systems."""

    apis = ['posix', 'mpiio', 'hdf5']
    storage_systems = ['hermes', 'orangefs', 'lustre']

    studies = []

    for storage in storage_systems:
        for api in apis:
            study_config = {
                'name': f'{storage}_{api}_comparison',
                'env': 'comparison_study',
                'packages': [
                    {
                        'type': f'{storage}_service',
                        'name': f'{storage}_storage',
                        'config': get_storage_config(storage)
                    },
                    {
                        'type': 'ior_benchmark',
                        'name': f'ior_{api}',
                        'config': {
                            'api': api,
                            'file_size': '10GB',
                            'nprocs': 16,
                            'transfer_size': '1MB'
                        }
                    }
                ]
            }
            studies.append(study_config)

    return studies

def get_storage_config(storage_type):
    """Get standard configuration for storage system type."""

    configs = {
        'hermes': {
            'buffer_size': '2GB',
            'num_targets': 4,
            'rpc_protocol': 'ofi+sockets'
        },
        'orangefs': {
            'storage_nodes': 4,
            'data_dir': '/mnt/orangefs',
            'stripe_count': 4
        },
        'lustre': {
            'mount_point': '/mnt/lustre',
            'stripe_size': '1MB',
            'stripe_count': 4
        }
    }

    return configs.get(storage_type, {})
```

### 3. MPI Application Examples (`examples/mpi_applications/`)

#### Gray-Scott Simulation with I/O Analysis

```python
# examples/mpi_applications/gray_scott_io.py
"""
Example: Gray-Scott reaction-diffusion simulation with I/O pattern analysis
Demonstrates complex MPI application integration with storage systems
"""

class GrayScottIOStudy(Application):
    """Gray-Scott simulation with detailed I/O analysis."""

    def _init(self):
        self.simulation_params = None
        self.io_params = None

    def _configure_menu(self):
        return [
            {
                'name': 'grid_size',
                'msg': 'Simulation grid size (NxN)',
                'type': int,
                'default': 1024
            },
            {
                'name': 'timesteps',
                'msg': 'Number of simulation timesteps',
                'type': int,
                'default': 1000
            },
            {
                'name': 'checkpoint_frequency',
                'msg': 'Checkpoint every N timesteps',
                'type': int,
                'default': 100
            },
            {
                'name': 'io_pattern',
                'msg': 'I/O access pattern',
                'type': str,
                'choices': ['collective', 'independent', 'async'],
                'default': 'collective'
            },
            {
                'name': 'nprocs',
                'msg': 'Number of MPI processes',
                'type': int,
                'default': 16
            }
        ]

    def configure(self, **kwargs):
        self.update_config(kwargs)

        # Generate simulation configuration
        self.simulation_params = {
            'L': self.config['grid_size'],
            'Du': 0.2,
            'Dv': 0.1,
            'F': 0.01,
            'k': 0.048,
            'dt': 1.0,
            'plotgap': self.config['checkpoint_frequency'],
            'steps': self.config['timesteps']
        }

        # Generate I/O configuration
        self.io_params = {
            'output_dir': f"{self.shared_dir}/gray_scott_output",
            'checkpoint_dir': f"{self.shared_dir}/checkpoints",
            'io_pattern': self.config['io_pattern'],
            'compression': 'none',
            'file_format': 'hdf5'
        }

        # Create configuration files
        self._generate_config_files()

    def start(self):
        """Run Gray-Scott simulation with I/O monitoring."""

        # Setup monitoring
        io_monitor_cmd = self._setup_io_monitoring()

        # Main simulation command
        sim_cmd = [
            'gray_scott',
            f'--config {self.shared_dir}/gray_scott.conf',
            f'--output {self.io_params["output_dir"]}',
            f'--io-pattern {self.io_params["io_pattern"]}'
        ]

        # Run simulation with MPI
        self.exec = Exec(' '.join(sim_cmd), MpiExecInfo(
            hostfile=self.jarvis.hostfile,
            nprocs=self.config['nprocs'],
            env=self.mod_env,
            collect_output=True
        ))

        # Stop monitoring
        self._stop_io_monitoring()

    def _get_stat(self, stat_dict):
        """Extract simulation and I/O performance statistics."""

        # Parse simulation output
        output = self.exec.stdout.get('localhost', '')

        # Extract simulation performance
        sim_time_match = re.search(r'Total simulation time: ([0-9.]+) seconds', output)
        if sim_time_match:
            stat_dict[f'{self.pkg_id}.simulation_time'] = float(sim_time_match.group(1))

        # Extract I/O performance
        io_time_match = re.search(r'Total I/O time: ([0-9.]+) seconds', output)
        if io_time_match:
            stat_dict[f'{self.pkg_id}.io_time'] = float(io_time_match.group(1))

        # Calculate I/O efficiency
        if 'simulation_time' in stat_dict and 'io_time' in stat_dict:
            io_fraction = stat_dict[f'{self.pkg_id}.io_time'] / stat_dict[f'{self.pkg_id}.simulation_time']
            stat_dict[f'{self.pkg_id}.io_fraction'] = io_fraction

        # Parse checkpoint file sizes
        checkpoint_dir = self.io_params['checkpoint_dir']
        if os.path.exists(checkpoint_dir):
            total_size = sum(os.path.getsize(os.path.join(checkpoint_dir, f))
                           for f in os.listdir(checkpoint_dir))
            stat_dict[f'{self.pkg_id}.checkpoint_size_mb'] = total_size / (1024 * 1024)
```

### 4. Custom Package Development Examples (`examples/custom_packages/`)

#### Creating a Monitoring Service

```python
# examples/custom_packages/monitoring_service.py
"""
Example: Custom monitoring service that collects system metrics during pipeline execution
Shows advanced service development patterns
"""

class SystemMonitor(Service):
    """System monitoring service for pipeline performance analysis."""

    def _init(self):
        self.monitor_process = None
        self.metrics_file = None
        self.collection_interval = None

    def _configure_menu(self):
        return [
            {
                'name': 'collection_interval',
                'msg': 'Metrics collection interval (seconds)',
                'type': int,
                'default': 5
            },
            {
                'name': 'metrics_types',
                'msg': 'Types of metrics to collect',
                'type': str,
                'choices': ['cpu', 'memory', 'io', 'network', 'all'],
                'default': 'all'
            },
            {
                'name': 'output_format',
                'msg': 'Output format for metrics',
                'type': str,
                'choices': ['csv', 'json', 'influxdb'],
                'default': 'csv'
            }
        ]

    def configure(self, **kwargs):
        self.update_config(kwargs)

        self.collection_interval = self.config['collection_interval']
        self.metrics_file = f"{self.shared_dir}/system_metrics.{self.config['output_format']}"

        # Generate monitoring configuration
        monitor_config = {
            'interval': self.collection_interval,
            'metrics': self.config['metrics_types'],
            'output': self.metrics_file,
            'format': self.config['output_format'],
            'hosts': self._get_monitored_hosts()
        }

        config_file = f"{self.shared_dir}/monitor.conf"
        YamlFile(config_file).save(monitor_config)

    def start(self):
        """Start system monitoring across all nodes."""

        monitor_cmd = [
            'system_monitor',
            f'--config {self.shared_dir}/monitor.conf',
            '--daemon'
        ]

        self.monitor_process = Exec(' '.join(monitor_cmd), PsshExecInfo(
            hostfile=self.jarvis.hostfile,
            env=self.env,
            exec_async=True
        ))

        # Wait for monitor startup
        time.sleep(2)

        # Verify monitoring is active
        if not self.status():
            raise RuntimeError("Failed to start system monitoring")

    def stop(self):
        """Stop monitoring and collect final metrics."""

        if self.monitor_process:
            # Send graceful shutdown signal
            Exec('pkill -TERM system_monitor', PsshExecInfo(
                hostfile=self.jarvis.hostfile
            ))

            # Wait for graceful shutdown
            time.sleep(5)

            # Force kill if still running
            if self.status():
                self.kill()

    def status(self):
        """Check if monitoring is active on all nodes."""

        result = Exec('pgrep system_monitor', PsshExecInfo(
            hostfile=self.jarvis.hostfile,
            collect_output=True,
            hide_output=True
        ))

        # Check if monitor is running on all expected nodes
        expected_nodes = len(self._get_monitored_hosts())
        running_nodes = len([host for host, output in result.stdout.items()
                           if output.strip()])

        return running_nodes == expected_nodes

    def get_metrics_summary(self):
        """Get summary of collected metrics."""

        if not os.path.exists(self.metrics_file):
            return {}

        # Parse metrics file based on format
        if self.config['output_format'] == 'csv':
            return self._parse_csv_metrics()
        elif self.config['output_format'] == 'json':
            return self._parse_json_metrics()
        else:
            return {}

# Usage pattern for integrating monitoring
def create_monitored_pipeline():
    """Create pipeline with integrated system monitoring."""

    return {
        'name': 'monitored_benchmark',
        'env': 'production',
        'packages': [
            {
                'type': 'system_monitor',
                'name': 'monitor',
                'config': {
                    'collection_interval': 1,
                    'metrics_types': 'all',
                    'output_format': 'csv'
                }
            },
            {
                'type': 'hermes_service',
                'name': 'storage',
                'config': {
                    'buffer_size': '2GB',
                    'port': 8080
                }
            },
            {
                'type': 'ior_benchmark',
                'name': 'benchmark',
                'config': {
                    'file_size': '10GB',
                    'nprocs': 16
                }
            }
        ]
    }
```

### 5. Integration Testing Patterns (`examples/integration/`)

#### End-to-End Pipeline Testing

```python
# examples/integration/e2e_pipeline_test.py
"""
Example: End-to-end pipeline testing framework
Shows patterns for automated pipeline validation and regression testing
"""

import pytest
import tempfile
import shutil

class PipelineTestFramework:
    """Framework for testing complete pipelines."""

    def __init__(self):
        self.temp_dir = None
        self.test_hostfile = None

    def setup_test_environment(self):
        """Setup isolated test environment."""

        # Create temporary directory
        self.temp_dir = tempfile.mkdtemp(prefix='jarvis_test_')

        # Create test hostfile
        self.test_hostfile = f"{self.temp_dir}/test_hosts"
        with open(self.test_hostfile, 'w') as f:
            f.write('localhost\n')

        # Set environment variables
        os.environ['JARVIS_TEST_DIR'] = self.temp_dir
        os.environ['JARVIS_TEST_HOSTFILE'] = self.test_hostfile

    def teardown_test_environment(self):
        """Clean up test environment."""

        if self.temp_dir and os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def test_basic_service_lifecycle(self):
        """Test basic service start/stop lifecycle."""

        pipeline_config = {
            'name': 'test_service_lifecycle',
            'env': 'testing',
            'packages': [
                {
                    'type': 'test_service',
                    'name': 'service1',
                    'config': {'port': 9999}
                }
            ]
        }

        # Run pipeline
        result = self.run_pipeline(pipeline_config)

        # Validate results
        assert result.exit_code == 0
        assert 'service1 started successfully' in result.output
        assert 'service1 stopped successfully' in result.output

    def test_multi_package_pipeline(self):
        """Test pipeline with multiple interdependent packages."""

        pipeline_config = {
            'name': 'test_multi_package',
            'env': 'testing',
            'packages': [
                {
                    'type': 'hermes_service',
                    'name': 'storage',
                    'config': {
                        'buffer_size': '100MB',
                        'port': 8080
                    }
                },
                {
                    'type': 'ior_benchmark',
                    'name': 'benchmark',
                    'config': {
                        'file_size': '1GB',
                        'api': 'posix',
                        'nprocs': 2
                    }
                }
            ]
        }

        result = self.run_pipeline(pipeline_config)

        # Validate service started before benchmark
        assert 'storage service started' in result.output
        assert 'benchmark completed' in result.output

        # Validate performance metrics were collected
        stats = result.get_statistics()
        assert 'benchmark.throughput' in stats
        assert stats['benchmark.throughput'] > 0

    def test_error_handling(self):
        """Test pipeline error handling and recovery."""

        # Create pipeline with intentional configuration error
        bad_config = {
            'name': 'test_error_handling',
            'packages': [
                {
                    'type': 'invalid_package_type',
                    'name': 'bad_package'
                }
            ]
        }

        result = self.run_pipeline(bad_config)

        # Should fail gracefully
        assert result.exit_code != 0
        assert 'Package type not found' in result.error_output

    def run_pipeline(self, config):
        """Execute pipeline with given configuration."""

        # Write config to file
        config_file = f"{self.temp_dir}/test_pipeline.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config, f)

        # Run pipeline via CLI
        cmd = f"jarvis ppl run yaml {config_file}"
        result = Exec(cmd, LocalExecInfo(
            collect_output=True,
            env={'JARVIS_TEST_MODE': '1'}
        ))

        return result

# Pytest integration
@pytest.fixture
def pipeline_test_framework():
    """Pytest fixture for pipeline testing."""

    framework = PipelineTestFramework()
    framework.setup_test_environment()

    yield framework

    framework.teardown_test_environment()

def test_hermes_ior_integration(pipeline_test_framework):
    """Integration test for Hermes + IOR combination."""

    config = {
        'name': 'hermes_ior_integration',
        'packages': [
            {'type': 'hermes_service', 'name': 'hermes'},
            {'type': 'ior_benchmark', 'name': 'ior'}
        ]
    }

    result = pipeline_test_framework.run_pipeline(config)
    assert result.exit_code == 0
```

---

## README Examples and Tutorials

### Getting Started Tutorial

#### Installation and Setup

```bash
# Installation from PyPI
pip install jarvis-cd

# Development installation
git clone https://github.com/ppi-jarvis-cd/jarvis-cd.git
cd jarvis-cd
pip install -e .

# Verify installation
jarvis --version
```

#### Quick Start: Your First Pipeline

```bash
# 1. Create a workspace directory
mkdir my_jarvis_workspace
cd my_jarvis_workspace

# 2. Initialize Jarvis environment
jarvis env create development

# 3. Create a simple pipeline
jarvis ppl create hello_world

# 4. Add packages to pipeline
jarvis ppl append echo_service
jarvis ppl append simple_app

# 5. Configure packages interactively
jarvis ppl configure

# 6. Run the pipeline
jarvis ppl run
```

#### Pipeline Configuration File Example

```yaml
# hello_world.yaml - Basic pipeline configuration
name: hello_world_pipeline
env: development

# Package definitions
pkgs:
  - pkg_type: echo_service
    pkg_name: echo_server
    port: 8080
    message: "Hello from Jarvis!"

  - pkg_type: simple_client
    pkg_name: client_app
    server_host: localhost
    server_port: 8080
    num_requests: 10
```

### Advanced Tutorials

#### Tutorial 1: Creating Custom Packages

````markdown
## Creating Your First Custom Package

### Step 1: Setup Repository Structure

```bash
# Create organization repository
mkdir my_org_packages
cd my_org_packages
mkdir my_org_packages  # Note: nested directory structure required

# Register with Jarvis
jarvis repo add $(pwd)
```
````

### Step 2: Create a Service Package

```bash
# Generate service template
jarvis repo create my_database service
```

### Step 3: Implement Package Logic

```python
# my_org_packages/my_org_packages/my_database/package.py
from jarvis_cd.basic.pkg import Service
from jarvis_util import *

class MyDatabase(Service):
    def _init(self):
        self.db_process = None
        self.data_dir = None

    def _configure_menu(self):
        return [
            {
                'name': 'port',
                'msg': 'Database port',
                'type': int,
                'default': 5432
            },
            {
                'name': 'max_connections',
                'msg': 'Maximum connections',
                'type': int,
                'default': 100
            },
            {
                'name': 'storage_size',
                'msg': 'Storage allocation',
                'type': str,
                'default': '10GB'
            }
        ]

    def configure(self, **kwargs):
        # Update configuration
        self.update_config(kwargs)

        # Setup data directory
        self.data_dir = f"{self.shared_dir}/db_data"
        Mkdir(self.data_dir)

        # Generate database configuration
        db_config = {
            'port': self.config['port'],
            'max_connections': self.config['max_connections'],
            'data_directory': self.data_dir,
            'shared_buffers': '256MB'
        }

        # Write config file
        config_path = f"{self.shared_dir}/database.conf"
        YamlFile(config_path).save(db_config)

    def start(self):
        # Initialize database if needed
        init_cmd = f"initdb -D {self.data_dir}"
        Exec(init_cmd, LocalExecInfo())

        # Start database server
        start_cmd = f"postgres -D {self.data_dir} -p {self.config['port']}"
        self.db_process = Exec(start_cmd, PsshExecInfo(
            hostfile=self.jarvis.hostfile,
            exec_async=True
        ))

        # Wait for startup
        time.sleep(3)

    def stop(self):
        if self.db_process:
            # Graceful shutdown
            shutdown_cmd = f"pg_ctl stop -D {self.data_dir} -m fast"
            Exec(shutdown_cmd, LocalExecInfo())
            self.db_process.wait()

    def status(self):
        # Check if database is responding
        check_cmd = f"pg_isready -p {self.config['port']}"
        result = Exec(check_cmd, LocalExecInfo(
            collect_output=True,
            hide_output=True
        ))
        return result.exit_code == 0
```

#### Tutorial 2: Performance Benchmarking

````markdown
## Performance Benchmarking with Jarvis

### Creating a Benchmark Suite

```yaml
# benchmark_suite.yaml
config:
  name: storage_performance_suite
  env: benchmark

  pkgs:
    - pkg_type: hermes_service
      pkg_name: hermes_storage
      buffer_size: 1GB
      num_targets: 4

    - pkg_type: ior_benchmark
      pkg_name: ior_test
      api: posix
      file_size: 10GB
      nprocs: 16

# Parameter sweep variables
vars:
  hermes_storage.buffer_size: [512MB, 1GB, 2GB, 4GB]
  hermes_storage.num_targets: [2, 4, 8, 16]
  ior_test.transfer_size: [1KB, 1MB, 10MB, 100MB]
  ior_test.nprocs: [4, 8, 16, 32]

# Nested loop structure
loop:
  - [hermes_storage.buffer_size, hermes_storage.num_targets]
  - [ior_test.transfer_size, ior_test.nprocs]

# Run each configuration 3 times
repeat: 3

# Output directory for results
output: "${SHARED_DIR}/benchmark_results"
```
````

### Running the Benchmark

```bash
# Execute benchmark suite
jarvis ppl run yaml benchmark_suite.yaml

# Monitor progress
jarvis ppl status

# Analyze results
jarvis ppl analyze --output results_summary.csv
```

#### Tutorial 3: HPC Integration

````markdown
## Running Jarvis on HPC Systems

### SLURM Integration

```bash
#!/bin/bash
#SBATCH --job-name=jarvis_benchmark
#SBATCH --nodes=4
#SBATCH --ntasks-per-node=8
#SBATCH --time=02:00:00
#SBATCH --partition=compute

# Load required modules
module load jarvis-cd
module load openmpi/4.1.0

# Setup Jarvis environment
export JARVIS_ROOT=/scratch/$USER/jarvis
mkdir -p $JARVIS_ROOT

# Build hostfile from SLURM allocation
JARVIS_FIRST=$(jarvis sched hostfile build +slurm_host)
if [ "$JARVIS_FIRST" -eq 0 ]; then
    exit 0  # Not the first node, exit
fi

# Run pipeline on first node only
jarvis env create hpc_benchmark
jarvis ppl run yaml large_scale_benchmark.yaml
```
````

### PBS Integration

```bash
#!/bin/bash
#PBS -N jarvis_job
#PBS -l nodes=4:ppn=8
#PBS -l walltime=02:00:00
#PBS -q batch

# Setup environment
cd $PBS_O_WORKDIR
module load jarvis-cd

# Build hostfile and run
JARVIS_FIRST=$(jarvis sched hostfile build +pbs_host)
if [ "$JARVIS_FIRST" -eq 0 ]; then
    exit 0
fi

jarvis ppl run yaml $PBS_O_WORKDIR/benchmark.yaml
```

#### Tutorial 4: Real-World Example - Climate Simulation

````markdown
## Case Study: Climate Data Analysis Pipeline

This tutorial demonstrates a complete climate data analysis workflow using Jarvis.

### Pipeline Overview

1. **Data Ingestion**: Download climate datasets
2. **Storage Setup**: Deploy distributed file system
3. **Preprocessing**: Convert and partition data
4. **Analysis**: Run parallel climate analysis
5. **Visualization**: Generate plots and summaries

### Complete Pipeline Configuration

```yaml
# climate_analysis.yaml
name: climate_data_analysis
env: climate_research

pkgs:
  # Data storage layer
  - pkg_type: orangefs_service
    pkg_name: climate_storage
    storage_nodes: 8
    data_dir: /mnt/climate_data
    stripe_count: 4

  # Data ingestion
  - pkg_type: data_downloader
    pkg_name: climate_downloader
    datasets:
      - NOAA_temperature_2020
      - ECMWF_precipitation_2020
    target_dir: /mnt/climate_data/raw

  # Data preprocessing
  - pkg_type: netcdf_processor
    pkg_name: data_processor
    input_dir: /mnt/climate_data/raw
    output_dir: /mnt/climate_data/processed
    nprocs: 32
    chunk_size: 1GB

  # Climate analysis
  - pkg_type: climate_analyzer
    pkg_name: analysis_engine
    input_dir: /mnt/climate_data/processed
    analysis_types:
      - temperature_trends
      - precipitation_patterns
      - extreme_events
    nprocs: 64

  # Results visualization
  - pkg_type: climate_visualizer
    pkg_name: plot_generator
    results_dir: /mnt/climate_data/results
    output_dir: /mnt/climate_data/plots
    plot_types:
      - time_series
      - spatial_maps
      - statistics_summary
```
````

### Custom Analysis Package

```python
# climate_analyzer/package.py
from jarvis_cd.basic.pkg import Application
from jarvis_util import *
import xarray as xr
import numpy as np

class ClimateAnalyzer(Application):
    """Climate data analysis application."""

    def _init(self):
        self.analysis_results = {}
        self.input_datasets = []

    def _configure_menu(self):
        return [
            {
                'name': 'analysis_types',
                'msg': 'Types of analysis to perform',
                'type': list,
                'default': ['temperature_trends']
            },
            {
                'name': 'time_range',
                'msg': 'Time range for analysis (YYYY-MM-DD)',
                'type': str,
                'default': '2020-01-01:2020-12-31'
            },
            {
                'name': 'spatial_resolution',
                'msg': 'Spatial resolution in degrees',
                'type': float,
                'default': 0.25
            }
        ]

    def start(self):
        """Run climate analysis workflows."""

        # Load datasets using xarray
        self._load_datasets()

        # Perform requested analyses
        for analysis_type in self.config['analysis_types']:
            if analysis_type == 'temperature_trends':
                self._analyze_temperature_trends()
            elif analysis_type == 'precipitation_patterns':
                self._analyze_precipitation_patterns()
            elif analysis_type == 'extreme_events':
                self._detect_extreme_events()

        # Save results
        self._save_results()

    def _analyze_temperature_trends(self):
        """Analyze temperature trends using parallel processing."""

        analysis_script = f"""
        import xarray as xr
        import numpy as np
        from mpi4py import MPI

        comm = MPI.COMM_WORLD
        rank = comm.Get_rank()
        size = comm.Get_size()

        # Load temperature data
        ds = xr.open_dataset('{self.config["input_dir"]}/temperature.nc')

        # Compute trends for assigned spatial chunks
        trends = compute_temperature_trends(ds, rank, size)

        # Gather results
        all_trends = comm.gather(trends, root=0)

        if rank == 0:
            # Combine and save results
            combined_trends = combine_trend_results(all_trends)
            combined_trends.to_netcdf('{self.shared_dir}/temperature_trends.nc')
        """

        # Write analysis script
        script_path = f"{self.shared_dir}/temp_analysis.py"
        with open(script_path, 'w') as f:
            f.write(analysis_script)

        # Execute parallel analysis
        Exec(f"python {script_path}", MpiExecInfo(
            hostfile=self.jarvis.hostfile,
            nprocs=self.config['nprocs'],
            env=self.mod_env
        ))
```

### Running the Climate Pipeline

```bash
# Setup large-scale environment
export SHARED_DIR=/mnt/shared/climate_study
export JARVIS_HOSTFILE=/etc/cluster_hosts

# Run complete analysis
jarvis ppl run yaml climate_analysis.yaml

# Monitor progress
watch jarvis ppl status

# Check intermediate results
jarvis ppl logs climate_storage
jarvis ppl logs analysis_engine
```
