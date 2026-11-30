<?php
namespace dndtools\discussions\controller;

class collection_controller
{
    private $db;
    private $helper;
    private $request;
    private $template;
    private $user;
    private $cache;
    private $collections;
    private $items;

    public function __construct($db, $helper, $request, $template, $user, $cache, $collections, $items)
    {
        $this->db = $db;
        $this->helper = $helper;
        $this->request = $request;
        $this->template = $template;
        $this->user = $user;
        $this->cache = $cache;
        $this->collections = $collections;
        $this->items = $items;
    }

    private function owner_id()
    {
        return $this->user->data['is_registered'] ? (int) $this->user->data['user_id'] : 0;
    }

    private function page_vars()
    {
        $this->template->assign_vars([
            'DND_PT' => $this->user->lang_name === 'pt_br',
            'DND_LOGGED_IN' => (bool) $this->owner_id(),
            'DND_LOGIN_URL' => '/forum/ucp.php?mode=login&redirect=' . rawurlencode('app.php/my-dnd'),
            'DND_INDEX_URL' => $this->helper->route('dndtools_collections_index'),
        ]);
    }

    private function render($template, $title)
    {
        $response = $this->helper->render($template, $title, 200, true);
        $response->headers->set('Cache-Control', 'private, no-store, max-age=0');
        $response->headers->set('X-Robots-Tag', 'noindex, nofollow');
        return $response;
    }

    private function require_owner()
    {
        if (!$this->owner_id())
        {
            throw new \phpbb\exception\http_exception(403, 'LOGIN_REQUIRED');
        }
    }

    private function check_post()
    {
        $this->require_owner();
        if (!check_form_key('dnd_my_dnd'))
        {
            throw new \phpbb\exception\http_exception(400, 'INVALID_FORM');
        }
    }

    private function collections()
    {
        $result = $this->db->sql_query('SELECT c.collection_id, c.name, COUNT(i.favorite_id) AS item_count FROM ' .
            $this->collections . ' c LEFT JOIN ' . $this->items . ' i ON i.collection_id = c.collection_id' .
            ' WHERE c.user_id = ' . $this->owner_id() .
            ' GROUP BY c.collection_id, c.name, c.name_clean ORDER BY c.name_clean, c.collection_id');
        $rows = [];
        while ($row = $this->db->sql_fetchrow($result))
        {
            $rows[] = $row;
        }
        $this->db->sql_freeresult($result);
        return $rows;
    }

    private function collection($id)
    {
        $result = $this->db->sql_query('SELECT collection_id, name FROM ' . $this->collections .
            ' WHERE collection_id = ' . (int) $id . ' AND user_id = ' . $this->owner_id());
        $row = $this->db->sql_fetchrow($result);
        $this->db->sql_freeresult($result);
        if (!$row)
        {
            throw new \phpbb\exception\http_exception(404, 'NO_FORUM');
        }
        return $row;
    }

    private function name_error($name, $exclude_id = 0)
    {
        $clean = utf8_clean_string($name);
        if ($name === '' || $clean === '' || utf8_strlen($name) > 80)
        {
            return 'invalid';
        }
        $sql = 'SELECT collection_id FROM ' . $this->collections . ' WHERE user_id = ' . $this->owner_id() .
            " AND name_clean = '" . $this->db->sql_escape($clean) . "'";
        if ($exclude_id)
        {
            $sql .= ' AND collection_id <> ' . (int) $exclude_id;
        }
        $result = $this->db->sql_query($sql);
        $exists = $this->db->sql_fetchrow($result);
        $this->db->sql_freeresult($result);
        return $exists ? 'duplicate' : '';
    }

    public function index()
    {
        $this->page_vars();
        $error = '';
        if ($this->request->is_set_post('action'))
        {
            $this->check_post();
            if ($this->request->variable('action', '') !== 'create')
            {
                throw new \phpbb\exception\http_exception(400, 'INVALID_FORM');
            }
            $name = trim($this->request->variable('name', '', true));
            $error = $this->name_error($name);
            if (!$error)
            {
                $this->db->sql_query('INSERT INTO ' . $this->collections . ' ' . $this->db->sql_build_array('INSERT', [
                    'user_id' => $this->owner_id(), 'name' => $name,
                    'name_clean' => utf8_clean_string($name), 'created_at' => time(),
                ]));
                redirect($this->helper->route('dndtools_collections_detail', [
                    'collection_id' => (int) $this->db->sql_nextid(),
                ]));
            }
        }
        if ($this->owner_id())
        {
            foreach ($this->collections() as $collection)
            {
                $this->template->assign_block_vars('collections', [
                    'NAME' => $collection['name'], 'COUNT' => (int) $collection['item_count'],
                    'URL' => $this->helper->route('dndtools_collections_detail', [
                        'collection_id' => (int) $collection['collection_id'],
                    ]),
                ]);
            }
            add_form_key('dnd_my_dnd');
        }
        $this->template->assign_var('DND_ERROR', $error);
        return $this->render('my_dnd_index.html', 'My D&D');
    }

    public function detail($collection_id)
    {
        $this->require_owner();
        $collection = $this->collection($collection_id);
        $error = '';
        if ($this->request->is_set_post('action'))
        {
            $this->check_post();
            $action = $this->request->variable('action', '');
            if ($action === 'rename')
            {
                $name = trim($this->request->variable('name', '', true));
                $error = $this->name_error($name, (int) $collection_id);
                if (!$error)
                {
                    $sql = 'UPDATE ' . $this->collections . ' SET ' . $this->db->sql_build_array('UPDATE', [
                        'name' => $name, 'name_clean' => utf8_clean_string($name),
                    ]) . ' WHERE collection_id = ' . (int) $collection_id . ' AND user_id = ' . $this->owner_id();
                    $this->db->sql_query($sql);
                    redirect($this->helper->route('dndtools_collections_detail', ['collection_id' => (int) $collection_id]));
                }
            }
            elseif ($action === 'delete')
            {
                $this->db->sql_transaction('begin');
                $this->db->sql_query('DELETE FROM ' . $this->items . ' WHERE collection_id = ' . (int) $collection_id);
                $this->db->sql_query('DELETE FROM ' . $this->collections . ' WHERE collection_id = ' . (int) $collection_id .
                    ' AND user_id = ' . $this->owner_id());
                $this->db->sql_transaction('commit');
                redirect($this->helper->route('dndtools_collections_index'));
            }
            elseif ($action === 'remove')
            {
                $favorite_id = $this->request->variable('favorite_id', 0);
                $this->db->sql_query('DELETE FROM ' . $this->items . ' WHERE favorite_id = ' . (int) $favorite_id .
                    ' AND collection_id = ' . (int) $collection_id);
                redirect($this->helper->route('dndtools_collections_detail', ['collection_id' => (int) $collection_id]));
            }
            else
            {
                throw new \phpbb\exception\http_exception(400, 'INVALID_FORM');
            }
        }

        $result = $this->db->sql_query('SELECT COUNT(*) AS count FROM ' . $this->items .
            ' WHERE collection_id = ' . (int) $collection_id);
        $count = (int) $this->db->sql_fetchfield('count');
        $this->db->sql_freeresult($result);
        $page = min(max(1, $this->request->variable('page', 1)), max(1, (int) ceil($count / 20)));
        $url = $this->helper->route('dndtools_collections_detail', ['collection_id' => (int) $collection_id]);
        $result = $this->db->sql_query_limit('SELECT favorite_id, record_kind, record_id FROM ' . $this->items .
            ' WHERE collection_id = ' . (int) $collection_id . ' ORDER BY favorite_id DESC', 20, ($page - 1) * 20);
        while ($row = $this->db->sql_fetchrow($result))
        {
            $record = $this->cached_record($row['record_kind'], (int) $row['record_id']);
            $this->template->assign_block_vars('favorites', [
                'ID' => (int) $row['favorite_id'],
                'NAME' => $record ? $record['name'] : $row['record_kind'] . ' #' . $row['record_id'],
                'URL' => $record ? ($this->user->lang_name === 'pt_br' ? '/pt-br' : '') . $record['path'] : '',
                'AVAILABLE' => (bool) $record,
            ]);
        }
        $this->db->sql_freeresult($result);
        $this->page_vars();
        $this->template->assign_vars([
            'DND_COLLECTION_NAME' => $collection['name'],
            'DND_COLLECTION_URL' => $url,
            'DND_ERROR' => $error,
            'DND_COUNT' => $count,
            'DND_PAGE' => $page,
            'DND_PREVIOUS_URL' => $page > 1 ? $url . '?page=' . ($page - 1) : '',
            'DND_NEXT_URL' => $page * 20 < $count ? $url . '?page=' . ($page + 1) : '',
        ]);
        add_form_key('dnd_my_dnd');
        return $this->render('my_dnd_detail.html', $collection['name']);
    }

    private function cached_record($kind, $id)
    {
        $key = '_dnd_record_' . $kind . '_' . $id;
        $cached = $this->cache->get($key);
        if ($cached !== false)
        {
            return $cached ?: null;
        }
        $record = \dndtools\discussions\event\posting_listener::record($kind, $id);
        $this->cache->put($key, $record ?: [], 300);
        return $record;
    }

    public function save($kind, $id)
    {
        $this->page_vars();
        $record = \dndtools\discussions\event\posting_listener::record($kind, (int) $id);
        if (!$record)
        {
            throw new \phpbb\exception\http_exception(404, 'NO_FORUM');
        }
        $error = '';
        if ($this->request->is_set_post('action'))
        {
            $this->check_post();
            if ($this->request->variable('action', '') !== 'save')
            {
                throw new \phpbb\exception\http_exception(400, 'INVALID_FORM');
            }
            $collection_id = $this->request->variable('collection_id', 0);
            $this->collection($collection_id);
            $sql = 'SELECT favorite_id FROM ' . $this->items . ' WHERE collection_id = ' . (int) $collection_id .
                " AND record_source = 'dndtools' AND record_kind = '" . $this->db->sql_escape($kind) .
                "' AND record_id = " . (int) $id;
            $result = $this->db->sql_query($sql);
            $exists = $this->db->sql_fetchrow($result);
            $this->db->sql_freeresult($result);
            if (!$exists)
            {
                $this->db->sql_query('INSERT INTO ' . $this->items . ' ' . $this->db->sql_build_array('INSERT', [
                    'collection_id' => (int) $collection_id, 'record_source' => 'dndtools',
                    'record_kind' => $kind, 'record_id' => (int) $id, 'created_at' => time(),
                ]));
            }
            redirect($this->helper->route('dndtools_collections_detail', ['collection_id' => (int) $collection_id]));
        }
        if ($this->owner_id())
        {
            foreach ($this->collections() as $collection)
            {
                $this->template->assign_block_vars('collections', [
                    'ID' => (int) $collection['collection_id'], 'NAME' => $collection['name'],
                ]);
            }
            add_form_key('dnd_my_dnd');
        }
        $this->template->assign_vars([
            'DND_RECORD_NAME' => $record['name'],
            'DND_RECORD_URL' => ($this->user->lang_name === 'pt_br' ? '/pt-br' : '') . $record['path'],
            'DND_SAVE_URL' => $this->helper->route('dndtools_collections_save', ['kind' => $kind, 'id' => (int) $id]),
            'DND_LOGIN_URL' => '/forum/ucp.php?mode=login&redirect=' .
                rawurlencode('app.php/my-dnd/save/' . $kind . '/' . (int) $id),
            'DND_ERROR' => $error,
        ]);
        return $this->render('my_dnd_save.html', 'My D&D');
    }
}
