<?php
// Local integration fixture for a catalog entry that was removed after saving.
if (PHP_SAPI !== 'cli' || getenv('DND_FORUM_LAB') !== '1')
{
    exit(1);
}

define('IN_PHPBB', true);
$phpbb_root_path = '/var/www/html/';
$phpEx = 'php';
require $phpbb_root_path . 'common.' . $phpEx;

$username = $argv[1] ?? '';
$collection_id = (int) ($argv[2] ?? 0);
if (!preg_match('/^chatqa_[a-f0-9]{8}$/', $username) || $collection_id < 1)
{
    throw new RuntimeException('Invalid temporary fixture target.');
}
$result = $db->sql_query('SELECT c.collection_id FROM ' . $table_prefix . 'dnd_collections c JOIN ' .
    USERS_TABLE . " u ON u.user_id = c.user_id WHERE u.username_clean = '" .
    $db->sql_escape($username) . "' AND c.collection_id = " . $collection_id);
$owned = $db->sql_fetchrow($result);
$db->sql_freeresult($result);
if (!$owned)
{
    throw new RuntimeException('Temporary collection not found.');
}
$db->sql_query('INSERT INTO ' . $table_prefix . 'dnd_collection_items ' .
    $db->sql_build_array('INSERT', [
        'collection_id' => $collection_id, 'record_source' => 'dndtools',
        'record_kind' => 'spell', 'record_id' => 999999999, 'created_at' => time(),
    ]));
echo "Missing reference fixture added.\n";
