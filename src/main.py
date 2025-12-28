"""Module defines the main entry point for the Apify Actor.

UUID Generator Actor - Generate UUIDs in bulk with multiple version support.
Supports UUID v1 (timestamp-based), v4 (random), and v5 (namespace-based).
"""

from __future__ import annotations

import csv
import io
import uuid
from datetime import datetime
from typing import Any

from apify import Actor


def get_namespace_uuid(namespace: str) -> uuid.UUID:
    """Convert namespace string to UUID object.
    
    Args:
        namespace: Namespace identifier ('dns', 'url', 'oid', 'x500', or a valid UUID string)
        
    Returns:
        UUID object for the namespace
    """
    namespace_map = {
        'dns': uuid.NAMESPACE_DNS,
        'url': uuid.NAMESPACE_URL,
        'oid': uuid.NAMESPACE_OID,
        'x500': uuid.NAMESPACE_X500,
    }
    
    if namespace.lower() in namespace_map:
        return namespace_map[namespace.lower()]
    
    # Try to parse as custom UUID
    try:
        return uuid.UUID(namespace)
    except ValueError:
        # Default to DNS namespace if invalid
        Actor.log.warning(f'Invalid namespace "{namespace}", using DNS namespace as fallback')
        return uuid.NAMESPACE_DNS


def format_uuid(uuid_obj: uuid.UUID, include_hyphens: bool, include_uppercase: bool) -> str:
    """Format UUID according to specified options.
    
    Args:
        uuid_obj: UUID object to format
        include_hyphens: Whether to include hyphens in the output
        include_uppercase: Whether to convert to uppercase
        
    Returns:
        Formatted UUID string
    """
    uuid_str = str(uuid_obj) if include_hyphens else uuid_obj.hex
    return uuid_str.upper() if include_uppercase else uuid_str


def generate_uuids(
    version: str,
    quantity: int,
    namespace: str | None = None,
    name: str | None = None,
    include_hyphens: bool = True,
    include_uppercase: bool = False,
    add_timestamp: bool = False,
    add_index: bool = False,
) -> list[dict[str, Any]]:
    """Generate UUIDs based on specified parameters.
    
    Args:
        version: UUID version ('v1', 'v4', or 'v5')
        quantity: Number of UUIDs to generate
        namespace: Namespace for v5 UUIDs
        name: Name for v5 UUIDs
        include_hyphens: Include hyphens in UUID format
        include_uppercase: Convert UUIDs to uppercase
        add_timestamp: Include generation timestamp
        add_index: Include sequential index
        
    Returns:
        List of dictionaries containing UUID data
    """
    results = []
    generation_time = datetime.utcnow().isoformat() + 'Z'
    
    for i in range(quantity):
        # Generate UUID based on version
        if version == 'v1':
            uuid_obj = uuid.uuid1()
        elif version == 'v5':
            if not name:
                raise ValueError('Name parameter is required for UUID v5 generation')
            namespace_uuid = get_namespace_uuid(namespace or 'dns')
            # For multiple v5 UUIDs, append index to name to ensure uniqueness
            unique_name = f'{name}_{i}' if quantity > 1 else name
            uuid_obj = uuid.uuid5(namespace_uuid, unique_name)
        else:  # v4 is default
            uuid_obj = uuid.uuid4()
        
        # Format UUID
        formatted_uuid = format_uuid(uuid_obj, include_hyphens, include_uppercase)
        
        # Build result object
        result: dict[str, Any] = {'uuid': formatted_uuid}
        
        if add_index:
            result['index'] = i + 1
        
        if add_timestamp:
            result['timestamp'] = generation_time
        
        result['version'] = version
        
        results.append(result)
    
    return results


async def main() -> None:
    """Define a main entry point for the Apify Actor.

    This coroutine is executed using `asyncio.run()`, so it must remain an asynchronous function for proper execution.
    Asynchronous execution is required for communication with Apify platform, and it also enhances performance in
    the field of web scraping significantly.
    """
    async with Actor:
        # Get input from the Actor
        actor_input = await Actor.get_input() or {}
        
        # Extract and validate input parameters
        uuid_version = actor_input.get('uuidVersion', 'v4')
        quantity = actor_input.get('quantity', 10)
        namespace = actor_input.get('namespace', 'dns')
        name = actor_input.get('name')
        output_format = actor_input.get('outputFormat', 'json')
        include_uppercase = actor_input.get('includeUppercase', False)
        include_hyphens = actor_input.get('includeHyphens', True)
        add_timestamp = actor_input.get('addTimestamp', False)
        add_index = actor_input.get('addIndex', False)
        
        Actor.log.info(f'Starting UUID generation: version={uuid_version}, quantity={quantity}, format={output_format}')
        
        # Validate inputs
        if quantity < 1 or quantity > 100000:
            raise ValueError('Quantity must be between 1 and 100,000')
        
        if uuid_version not in ['v1', 'v4', 'v5']:
            raise ValueError('UUID version must be v1, v4, or v5')
        
        if uuid_version == 'v5' and not name:
            raise ValueError('Name parameter is required for UUID v5 generation')
        
        if output_format not in ['json', 'csv', 'txt']:
            raise ValueError('Output format must be json, csv, or txt')
        
        try:
            # Generate UUIDs
            Actor.log.info('Generating UUIDs...')
            uuids_data = generate_uuids(
                version=uuid_version,
                quantity=quantity,
                namespace=namespace,
                name=name,
                include_hyphens=include_hyphens,
                include_uppercase=include_uppercase,
                add_timestamp=add_timestamp,
                add_index=add_index,
            )
            
            Actor.log.info(f'Successfully generated {len(uuids_data)} UUIDs')
            
            # Save to dataset based on output format
            if output_format == 'json':
                # Push all UUIDs to dataset as JSON
                await Actor.push_data(uuids_data)
                Actor.log.info('UUIDs saved to dataset in JSON format')
                
            elif output_format == 'csv':
                # Create CSV string
                if uuids_data:
                    output = io.StringIO()
                    writer = csv.DictWriter(output, fieldnames=uuids_data[0].keys())
                    writer.writeheader()
                    writer.writerows(uuids_data)
                    csv_content = output.getvalue()
                    
                    # Save CSV to key-value store
                    await Actor.set_value('OUTPUT', csv_content, content_type='text/csv')
                    Actor.log.info('UUIDs saved to key-value store in CSV format')
                    
                    # Also push to dataset for compatibility
                    await Actor.push_data(uuids_data)
                
            elif output_format == 'txt':
                # Create plain text with one UUID per line
                txt_content = '\n'.join(item['uuid'] for item in uuids_data)
                
                # Save to key-value store
                await Actor.set_value('OUTPUT', txt_content, content_type='text/plain')
                Actor.log.info('UUIDs saved to key-value store in TXT format')
                
                # Also push to dataset for compatibility
                await Actor.push_data(uuids_data)
            
            # Log summary statistics
            Actor.log.info('=' * 50)
            Actor.log.info('Generation Summary:')
            Actor.log.info(f'  UUID Version: {uuid_version}')
            Actor.log.info(f'  Total Generated: {len(uuids_data)}')
            Actor.log.info(f'  Output Format: {output_format}')
            if uuid_version == 'v5':
                Actor.log.info(f'  Namespace: {namespace}')
                Actor.log.info(f'  Name: {name}')
            Actor.log.info(f'  Sample UUID: {uuids_data[0]["uuid"]}')
            Actor.log.info('=' * 50)
            
        except Exception as e:
            Actor.log.error(f'Error generating UUIDs: {e!s}')
            raise
