import platform
import subprocess
import hashlib
import json
import uuid
import psutil
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

class WindowsSystemFingerprint:
    @staticmethod
    def get_cpu_info():
        """Get CPU information"""
        try:
            # Get CPU info using wmic
            result = subprocess.run(['wmic', 'cpu', 'get', 'ProcessorId', '/value'], 
                                  capture_output=True, text=True, shell=True)
            cpu_id = None
            for line in result.stdout.split('\n'):
                if 'ProcessorId=' in line:
                    cpu_id = line.split('=')[1].strip()
                    break
            
            return {
                'processor_id': cpu_id,
                'processor_name': platform.processor(),
                'architecture': platform.architecture()[0],
                'cpu_count': psutil.cpu_count(),
                'cpu_count_logical': psutil.cpu_count(logical=True),
            }
        except Exception as e:
            return {'error': str(e)}

    @staticmethod
    def get_motherboard_info():
        """Get motherboard information"""
        try:
            # Get motherboard serial number
            result = subprocess.run(['wmic', 'baseboard', 'get', 'SerialNumber', '/value'], 
                                  capture_output=True, text=True, shell=True)
            mb_serial = None
            for line in result.stdout.split('\n'):
                if 'SerialNumber=' in line:
                    mb_serial = line.split('=')[1].strip()
                    break
            
            # Get motherboard manufacturer and product
            result2 = subprocess.run(['wmic', 'baseboard', 'get', 'Manufacturer,Product', '/value'], 
                                   capture_output=True, text=True, shell=True)
            mb_manufacturer = None
            mb_product = None
            for line in result2.stdout.split('\n'):
                if 'Manufacturer=' in line:
                    mb_manufacturer = line.split('=')[1].strip()
                elif 'Product=' in line:
                    mb_product = line.split('=')[1].strip()
            
            return {
                'serial_number': mb_serial,
                'manufacturer': mb_manufacturer,
                'product': mb_product,
            }
        except Exception as e:
            return {'error': str(e)}

    @staticmethod
    def get_disk_info():
        """Get disk information"""
        try:
            # Get disk serial numbers
            result = subprocess.run(['wmic', 'diskdrive', 'get', 'SerialNumber', '/value'], 
                                  capture_output=True, text=True, shell=True)
            disk_serials = []
            for line in result.stdout.split('\n'):
                if 'SerialNumber=' in line:
                    serial = line.split('=')[1].strip()
                    if serial:
                        disk_serials.append(serial)
            
            # Get disk usage info
            disk_usage = []
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disk_usage.append({
                        'device': partition.device,
                        'mountpoint': partition.mountpoint,
                        'fstype': partition.fstype,
                        'total': usage.total,
                    })
                except PermissionError:
                    continue
            
            return {
                'serial_numbers': disk_serials,
                'disk_usage': disk_usage,
            }
        except Exception as e:
            return {'error': str(e)}

    @staticmethod
    def get_network_info():
        """Get network adapter information"""
        try:
            # Get MAC addresses
            mac_addresses = []
            for interface_name, interface_addresses in psutil.net_if_addrs().items():
                for address in interface_addresses:
                    if address.family == psutil.AF_LINK:
                        mac_addresses.append({
                            'interface': interface_name,
                            'mac': address.address
                        })
            
            return {
                'mac_addresses': mac_addresses,
                'hostname': platform.node(),
            }
        except Exception as e:
            return {'error': str(e)}

    @staticmethod
    def get_memory_info():
        """Get memory information"""
        try:
            # Get physical memory info
            result = subprocess.run(['wmic', 'memorychip', 'get', 'SerialNumber,PartNumber', '/value'], 
                                  capture_output=True, text=True, shell=True)
            memory_serials = []
            memory_parts = []
            for line in result.stdout.split('\n'):
                if 'SerialNumber=' in line:
                    serial = line.split('=')[1].strip()
                    if serial:
                        memory_serials.append(serial)
                elif 'PartNumber=' in line:
                    part = line.split('=')[1].strip()
                    if part:
                        memory_parts.append(part)
            
            memory = psutil.virtual_memory()
            return {
                'serial_numbers': memory_serials,
                'part_numbers': memory_parts,
                'total_memory': memory.total,
                'available_memory': memory.available,
            }
        except Exception as e:
            return {'error': str(e)}

    @staticmethod
    def get_system_info():
        """Get general system information"""
        try:
            # Get system UUID
            result = subprocess.run(['wmic', 'csproduct', 'get', 'UUID', '/value'], 
                                  capture_output=True, text=True, shell=True)
            system_uuid = None
            for line in result.stdout.split('\n'):
                if 'UUID=' in line:
                    system_uuid = line.split('=')[1].strip()
                    break
            
            # Get BIOS info
            result2 = subprocess.run(['wmic', 'bios', 'get', 'SerialNumber', '/value'], 
                                   capture_output=True, text=True, shell=True)
            bios_serial = None
            for line in result2.stdout.split('\n'):
                if 'SerialNumber=' in line:
                    bios_serial = line.split('=')[1].strip()
                    break
            
            return {
                'system_uuid': system_uuid,
                'bios_serial': bios_serial,
                'machine': platform.machine(),
                'system': platform.system(),
                'release': platform.release(),
                'version': platform.version(),
                'node': platform.node(),
            }
        except Exception as e:
            return {'error': str(e)}

    @classmethod
    def generate_fingerprint(cls):
        """Generate complete system fingerprint"""
        fingerprint_data = {
            'cpu': cls.get_cpu_info(),
            'motherboard': cls.get_motherboard_info(),
            'disk': cls.get_disk_info(),
            'network': cls.get_network_info(),
            'memory': cls.get_memory_info(),
            'system': cls.get_system_info(),
        }
        
        # Create a stable hash from the hardware info
        fingerprint_string = json.dumps(fingerprint_data, sort_keys=True, default=str)
        fingerprint_hash = hashlib.sha256(fingerprint_string.encode()).hexdigest()
        
        return {
            'fingerprint': fingerprint_hash,
            'details': fingerprint_data,
            'timestamp': psutil.boot_time(),
        }

# Django Views
@csrf_exempt
@require_http_methods(["GET", "POST"])
def get_system_fingerprint(request):
    """API endpoint to get Windows system fingerprint"""
    try:
        fingerprint_data = WindowsSystemFingerprint.generate_fingerprint()
        return JsonResponse({
            'success': True,
            'fingerprint': fingerprint_data['fingerprint'],
            'details': fingerprint_data['details'],
            'timestamp': fingerprint_data['timestamp'],
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@csrf_exempt
@require_http_methods(["GET"])
def get_simple_fingerprint(request):
    """Get a simple system fingerprint for licensing"""
    try:
        # Get only essential hardware info for licensing
        cpu_info = WindowsSystemFingerprint.get_cpu_info()
        motherboard_info = WindowsSystemFingerprint.get_motherboard_info()
        system_info = WindowsSystemFingerprint.get_system_info()
        
        # Create simple fingerprint from essential components
        essential_data = {
            'cpu_id': cpu_info.get('processor_id'),
            'motherboard_serial': motherboard_info.get('serial_number'),
            'system_uuid': system_info.get('system_uuid'),
            'bios_serial': system_info.get('bios_serial'),
        }
        
        # Remove None values
        essential_data = {k: v for k, v in essential_data.items() if v is not None}
        
        fingerprint_string = json.dumps(essential_data, sort_keys=True)
        simple_fingerprint = hashlib.md5(fingerprint_string.encode()).hexdigest()
        
        return JsonResponse({
            'success': True,
            'fingerprint': simple_fingerprint,
            'components': essential_data,
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)