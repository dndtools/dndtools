<?php
// Local integration check: deleting a temporary account removes its collections.
if (PHP_SAPI !== 'cli' || getenv('DND_FORUM_LAB') !== '1')
{
    exit(1);
}

define('IN_PHPBB', true);
$phpbb_root_path = '/var/www/html/';
$phpEx = 'php';
require $phpbb_root_path . 'common.' . $phpEx;
require_once $phpbb_root_path . 'includes/functions_user.' . $phpEx;

$username = $argv[1] ?? '';
if (!preg_match('/^chatqa_[a-f0-9]{8}$/', $username))
{
    throw new RuntimeException('Invalid temporary username.');
}
$result = $db->sql_query("SELECT user_id FROM " . USERS_TABLE .
    " WHERE username_clean = '" . $db->sql_escape($username) . "'");
$user_id = (int) $db->sql_fetchfield('user_id');
$db->sql_freeresult($result);
if (!$user_id)
{
    throw new RuntimeException('Temporary user not found.');
}
$collections = $table_prefix . 'dnd_collections';
$items = $table_prefix . 'dnd_collection_items';
$result = $db->sql_query('SELECT COUNT(*) AS count FROM ' . $collections . ' WHERE user_id = ' . $user_id);
$before = (int) $db->sql_fetchfield('count');
$db->sql_freeresult($result);
if (!$before)
{
    throw new RuntimeException('No collection to test cleanup.');
}
$result = $db->sql_query('SELECT COUNT(*) AS count FROM ' . $items . ' i JOIN ' . $collections .
    ' c ON c.collection_id = i.collection_id WHERE c.user_id = ' . $user_id);
$before_items = (int) $db->sql_fetchfield('count');
$db->sql_freeresult($result);
if (!$before_items)
{
    throw new RuntimeException('No saved reference to test cleanup.');
}
$result = $db->sql_query('SELECT collection_id FROM ' . $collections . ' WHERE user_id = ' . $user_id);
$collection_ids = [];
while ($row = $db->sql_fetchrow($result))
{
    $collection_ids[] = (int) $row['collection_id'];
}
$db->sql_freeresult($result);
user_delete('remove', $user_id);
$result = $db->sql_query('SELECT COUNT(*) AS count FROM ' . $collections . ' WHERE user_id = ' . $user_id);
$after = (int) $db->sql_fetchfield('count');
$db->sql_freeresult($result);
$result = $db->sql_query('SELECT COUNT(*) AS count FROM ' . $items .
    ' WHERE ' . $db->sql_in_set('collection_id', $collection_ids));
$after_items = (int) $db->sql_fetchfield('count');
$db->sql_freeresult($result);
if ($after || $after_items)
{
    throw new RuntimeException('Account deletion left collections or references behind.');
}
echo "Account collection cleanup passed.\n";
