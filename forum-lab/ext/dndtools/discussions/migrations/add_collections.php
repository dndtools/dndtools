<?php
namespace dndtools\discussions\migrations;

class add_collections extends \phpbb\db\migration\migration
{
    static public function depends_on()
    {
        return ['\dndtools\discussions\migrations\install_schema'];
    }

    public function update_schema()
    {
        return ['add_tables' => [
            $this->table_prefix . 'dnd_collections' => [
                'COLUMNS' => [
                    'collection_id' => ['UINT', null, 'auto_increment'],
                    'user_id' => ['UINT', 0],
                    'name' => ['VCHAR:80', ''],
                    'name_clean' => ['VCHAR:80', ''],
                    'created_at' => ['TIMESTAMP', 0],
                ],
                'PRIMARY_KEY' => 'collection_id',
                'KEYS' => ['owner_name' => ['UNIQUE', ['user_id', 'name_clean']]],
            ],
            $this->table_prefix . 'dnd_collection_items' => [
                'COLUMNS' => [
                    'favorite_id' => ['UINT', null, 'auto_increment'],
                    'collection_id' => ['UINT', 0],
                    'record_source' => ['VCHAR:20', 'dndtools'],
                    'record_kind' => ['VCHAR:40', ''],
                    'record_id' => ['UINT', 0],
                    'created_at' => ['TIMESTAMP', 0],
                ],
                'PRIMARY_KEY' => 'favorite_id',
                'KEYS' => [
                    'record' => ['UNIQUE', ['collection_id', 'record_source', 'record_kind', 'record_id']],
                ],
            ],
        ]];
    }

    public function revert_schema()
    {
        return ['drop_tables' => [
            $this->table_prefix . 'dnd_collection_items',
            $this->table_prefix . 'dnd_collections',
        ]];
    }
}
