<?php
// Enable the catalog discussion and Markdown extensions after a verified forum backup.
if (PHP_SAPI !== 'cli' || (getenv('DND_FORUM_LAB') !== '1' && getenv('DND_FORUM_PRODUCTION') !== '1'))
{
    fwrite(STDERR, "Forum container only.\n");
    exit(1);
}

define('IN_PHPBB', true);
$phpbb_root_path = '/var/www/html/';
$phpEx = 'php';
require $phpbb_root_path . 'common.' . $phpEx;

$extensions = $phpbb_container->get('ext.manager');
$collections_migration = '\\dndtools\\discussions\\migrations\\add_collections';
if ($extensions->is_enabled('dndtools/discussions') &&
    $phpbb_container->get('migrator')->migration_state($collections_migration) === false)
{
    // phpBB runs new extension migrations when the extension is enabled again.
    $extensions->disable('dndtools/discussions');
}
foreach (['dndtools/discussions', 'alfredoramos/markdown'] as $name)
{
    if (!$extensions->is_enabled($name))
    {
        if (!$extensions->is_available($name))
        {
            throw new RuntimeException("Extension unavailable: $name");
        }
        $extensions->enable($name);
    }
    fwrite(STDOUT, "Enabled: $name\n");
}
$cache->purge();
