"""Exercise private phpBB collections against the local, backed-up forum lab."""

import re
import secrets
import subprocess
import time
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parents[2]
CONTAINER = "dndtools-forum_lab-1"
BASE = "http://127.0.0.1:18766"
RECORD = "/spells/dragons-of-faerun--26/abate-dracorage--1094/"


def docker(*args, input_text=None):
    result = subprocess.run(["docker", *args], input=input_text, text=True,
                            capture_output=True, check=False)
    if result.returncode:
        raise RuntimeError(result.stderr or result.stdout)
    return result.stdout


def login(page, username, password, from_save=False):
    if from_save:
        page.get_by_role("link", name="Entrar").click()
    else:
        page.goto(BASE + "/forum/ucp.php?mode=login")
    page.locator('input[name="username"]').fill(username)
    page.locator('input[name="password"]').fill(password)
    time.sleep(6)  # phpBB rejects immediate form submissions.
    page.locator('input[name="login"]').click()
    assert username in page.locator("body").inner_text()


def main():
    username = "chatqa_" + secrets.token_hex(4)
    other_username = "chatqa_" + secrets.token_hex(4)
    password = secrets.token_urlsafe(24)
    other_password = secrets.token_urlsafe(24)
    name = "My D&D QA " + secrets.token_hex(3)
    docker("cp", str(ROOT / "forum-lab/tests/smoke-user.php"),
           f"{CONTAINER}:/tmp/dndtools-smoke-user.php")
    docker("cp", str(ROOT / "forum-lab/tests/verify-collection-cleanup.php"),
           f"{CONTAINER}:/tmp/dndtools-verify-collection-cleanup.php")
    docker("cp", str(ROOT / "forum-lab/tests/inject-missing-reference.php"),
           f"{CONTAINER}:/tmp/dndtools-inject-missing-reference.php")
    created = []
    try:
        for user, secret in ((username, password), (other_username, other_password)):
            docker("exec", "-i", "-e", "DND_FORUM_LAB=1", "-u", "www-data", CONTAINER,
                   "php", "/tmp/dndtools-smoke-user.php", "create", user, input_text=secret)
            created.append(user)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            try:
                page = browser.new_page(viewport={"width": 390, "height": 844})
                page.goto(BASE + "/pt-br" + RECORD)
                save_link = page.get_by_role("link", name="Salvar em Meu D&D")
                expect(save_link).to_be_visible()
                assert save_link.get_attribute("href").startswith(
                    "/forum/app.php/my-dnd/save/spell/1094")
                response = page.goto(BASE + save_link.get_attribute("href"))
                assert "no-store" in response.headers["cache-control"]
                assert response.headers["x-robots-tag"] == "noindex, nofollow"
                expect(page.get_by_text("Entre no fórum para salvar", exact=False)).to_be_visible()
                unauthorized = page.request.post(BASE + "/forum/app.php/my-dnd", form={
                    "action": "create", "name": "unauthorized",
                })
                assert unauthorized.status == 403, unauthorized.status

                login(page, username, password, from_save=True)
                assert "/my-dnd/save/spell/1094" in page.url
                expect(page.get_by_text("Crie sua primeira coleção", exact=False)).to_be_visible()
                page.goto(BASE + "/forum/app.php/my-dnd?dnd_lang=en-us")
                expect(page.get_by_role("heading", name="My collections")).to_be_visible()
                expect(page.get_by_label("New collection")).to_be_visible()
                page.goto(BASE + "/forum/app.php/my-dnd?dnd_lang=pt-br")
                expect(page.get_by_role("heading", name="Minhas coleções")).to_be_visible()
                expect(page.get_by_label("Nova coleção")).to_be_visible()
                invalid_csrf = page.request.post(BASE + "/forum/app.php/my-dnd", form={
                    "action": "create", "name": "bad csrf",
                })
                assert invalid_csrf.status == 400, invalid_csrf.status
                page.get_by_label("Nova coleção").fill(name)
                time.sleep(2)
                page.get_by_role("button", name="Criar coleção").click()
                expect(page.get_by_role("heading", name=name)).to_be_visible()
                collection_url = page.url
                match = re.search(r"/my-dnd/collection/(\d+)", collection_url)
                assert match
                expect(page.get_by_text("Nenhuma referência salva", exact=False)).to_be_visible()
                docker("exec", "-e", "DND_FORUM_LAB=1", "-u", "www-data", CONTAINER,
                       "php", "/tmp/dndtools-inject-missing-reference.php", username, match.group(1))
                page.reload()
                expect(page.get_by_text("spell #999999999 — indisponível")).to_be_visible()
                time.sleep(2)
                page.get_by_role("button", name="Remover").click()
                expect(page.get_by_text("Nenhuma referência salva", exact=False)).to_be_visible()
                page.goto(BASE + "/forum/app.php/my-dnd?dnd_lang=pt-br")
                page.get_by_label("Nova coleção").fill(name.upper())
                time.sleep(2)
                page.get_by_role("button", name="Criar coleção").click()
                expect(page.get_by_role("alert")).to_contain_text("já tem uma coleção")
                expect(page.get_by_role("link", name=name, exact=True)).to_have_count(1)
                page.get_by_label("Nova coleção").fill("   ")
                time.sleep(2)
                page.get_by_role("button", name="Criar coleção").click()
                expect(page.get_by_role("alert")).to_contain_text("Informe um nome")

                other = browser.new_page(viewport={"width": 390, "height": 844})
                login(other, other_username, other_password)
                assert other.goto(collection_url).status == 404
                other.goto(BASE + "/forum/app.php/my-dnd?dnd_lang=pt-br")
                assert name not in other.locator("body").inner_text()

                page.goto(BASE + "/pt-br" + RECORD)
                page.get_by_role("link", name="Salvar em Meu D&D").click()
                expect(page.get_by_label("Coleção")).to_be_visible()
                time.sleep(2)
                page.get_by_role("button", name="Salvar referência").click()
                expect(page.get_by_role("link", name="Abate Dracorage")).to_be_visible()
                page.goto(BASE + "/pt-br" + RECORD)
                page.get_by_role("link", name="Salvar em Meu D&D").click()
                time.sleep(2)
                page.get_by_role("button", name="Salvar referência").click()
                expect(page.get_by_role("button", name="Remover")).to_have_count(1)
                renamed = name + " renamed"
                page.get_by_label("Nome da coleção").fill(renamed)
                time.sleep(2)
                page.get_by_role("button", name="Renomear").click()
                expect(page.get_by_role("heading", name=renamed)).to_be_visible()
                time.sleep(2)
                page.get_by_role("button", name="Remover").click()
                expect(page.get_by_text("Nenhuma referência salva", exact=False)).to_be_visible()
                page.on("dialog", lambda dialog: dialog.accept())
                time.sleep(2)
                page.get_by_role("button", name="Excluir coleção").click()
                expect(page.get_by_text("Nenhuma coleção ainda")).to_be_visible()
                cleanup_name = name + " <img src=x onerror=alert(1)>"
                page.get_by_label("Nova coleção").fill(cleanup_name)
                time.sleep(2)
                page.get_by_role("button", name="Criar coleção").click()
                expect(page.get_by_role("heading", name=cleanup_name)).to_be_visible()
                assert page.locator("img[onerror]").count() == 0
                page.goto(BASE + "/pt-br" + RECORD)
                page.get_by_role("link", name="Salvar em Meu D&D").click()
                time.sleep(2)
                page.get_by_role("button", name="Salvar referência").click()
                expect(page.get_by_role("link", name="Abate Dracorage")).to_be_visible()
                assert "cleanup passed" in docker(
                    "exec", "-e", "DND_FORUM_LAB=1", "-u", "www-data", CONTAINER,
                    "php", "/tmp/dndtools-verify-collection-cleanup.php", username)
                created.remove(username)
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                print("My D&D EN/PT, login, CSRF, privacy, CRUD, stale records, cleanup and mobile passed.")
            finally:
                browser.close()
    finally:
        for user in reversed(created):
            docker("exec", "-e", "DND_FORUM_LAB=1", "-u", "www-data", CONTAINER,
                   "php", "/tmp/dndtools-smoke-user.php", "delete", user)


if __name__ == "__main__":
    main()
