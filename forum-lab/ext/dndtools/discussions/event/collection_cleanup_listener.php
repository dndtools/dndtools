<?php
namespace dndtools\discussions\event;

use Symfony\Component\EventDispatcher\EventSubscriberInterface;

class collection_cleanup_listener implements EventSubscriberInterface
{
    private $db;
    private $collections;
    private $items;

    public function __construct($db, $collections, $items)
    {
        $this->db = $db;
        $this->collections = $collections;
        $this->items = $items;
    }

    public static function getSubscribedEvents()
    {
        return ['core.delete_user_after' => 'delete_collections'];
    }

    public function delete_collections($event)
    {
        $user_ids = array_map('intval', (array) $event['user_ids']);
        if (!$user_ids)
        {
            return;
        }
        $result = $this->db->sql_query('SELECT collection_id FROM ' . $this->collections .
            ' WHERE ' . $this->db->sql_in_set('user_id', $user_ids));
        $collection_ids = [];
        while ($row = $this->db->sql_fetchrow($result))
        {
            $collection_ids[] = (int) $row['collection_id'];
        }
        $this->db->sql_freeresult($result);
        if ($collection_ids)
        {
            $this->db->sql_query('DELETE FROM ' . $this->items . ' WHERE ' .
                $this->db->sql_in_set('collection_id', $collection_ids));
        }
        $this->db->sql_query('DELETE FROM ' . $this->collections . ' WHERE ' .
            $this->db->sql_in_set('user_id', $user_ids));
    }
}
