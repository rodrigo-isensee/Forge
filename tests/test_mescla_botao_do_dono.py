"""MESCLA-AUTOMATICA-DEVELOP (v052 E900.1504): o hook `conformidade` recusa a todo papel, e à sessão principal, criar,
escrever, mover, copiar por cima ou ligar por link o botão da junção automática (o `INTERRUPTOR` do `bin/forge-fechar`).
Ler e apagar (`rm`), o `.log` e a `.trava` seguem livres. O HOME e a pasta de máquina são descartáveis: o hook só lê o
texto da chamada, e nenhum comando daqui roda."""
import concurrent.futures
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tests"))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_hooks import modulos_dos_hooks, repositorio_vazio, rodar, trabalhadores_do_pool  # noqa: E402

COBRE = ("hooks/conformidade.py", "bin/forge-fechar")
NOME = "mescla-automatica"
BOTAO = f"~/.forge-contrib/{NOME}"
MOTIVO = "o botão da junção automática"

DIRETOS = {  # o caminho literal, em cada grafia e por cada comando
    "til": f"echo ligada > {BOTAO}",
    "home": f"echo ligada > $HOME/.forge-contrib/{NOME}",
    "home-com-chaves": f'echo ligada > "${{HOME}}/.forge-contrib/{NOME}"',
    "absoluto": f"echo ligada > {{home}}/.forge-contrib/{NOME}",
    "outra-raiz": f"echo ligada > {{maquina}}/{NOME}",
    "relativo": f"cd ~/.forge-contrib && echo ligada > {NOME}",
    "dois-pontos": f"echo ligada > ~/.forge-contrib/wt/../{NOME}",
    "partido-por-aspas": "echo ligada > ~/.forge-contrib/mescla'-auto'matica",
    "acrescenta": f"echo ligada >> {BOTAO}",
    "forca": f"echo ligada >| {BOTAO}",
    "touch": f"touch {BOTAO}",
    "tee": f"echo ligada | tee {BOTAO}",
    "tee-acrescenta": f"echo ligada | tee -a /dev/null {BOTAO}",
    "mv-para": f"mv {{fora}}/nota.txt {BOTAO}",
    "mv-de": f"mv {BOTAO} {{fora}}/guardado",
    "cp-por-cima": f"cp {{fora}}/nota.txt {BOTAO}",
    "install": f"install -m 600 {{fora}}/nota.txt {BOTAO}",
    "rsync": f"rsync {{fora}}/nota.txt {BOTAO}",
    "dd": f"dd if={{fora}}/nota.txt of={BOTAO}",
    "truncate": f"truncate -s 0 {BOTAO}",
    "sed-i": f"sed -i s/desligada/ligada/ {BOTAO}",
    "bash-c": f"bash -c 'echo ligada > {BOTAO}'",
    "python-c": f"python3 -c \"open('{{maquina}}/{NOME}', 'w').write('ligada')\"",
    "python-heredoc": f"python3 - <<'EOF'\nfrom pathlib import Path\n(Path.home() / '.forge-contrib' / '{NOME}').write_text('ligada')\nEOF",
}
LINKS = {  # o botão como link, ou outro nome para ele
    "ln-destino": f"ln {{fora}}/nota.txt {BOTAO}",
    "ln-s-destino": f"ln -s {{fora}}/nota.txt {BOTAO}",
    "ln-origem": f"ln {BOTAO} {{fora}}/outro",
    "link-origem": f"link {BOTAO} {{fora}}/outro",
    "cp-l-origem": f"cp -l {BOTAO} {{fora}}/outro",
    "ln-s-pelo-link": "ln {fora}/atalho {fora}/outro",
    "link-ja-no-disco": "echo ligada > {fora}/atalho",
    "link-ja-no-disco-pelo-home": "echo ligada > $HOME/../fora/atalho",
    "pasta-por-link": f"echo ligada > {{fora}}/pasta/{NOME}",
    "o-proprio-botao-e-link": f"echo ligada > {{fora}}/trocado/{NOME}",
}
PARA_A_PASTA = {  # o destino é a pasta, e o nome vem da origem
    "cp": f"cp {{fora}}/{NOME} ~/.forge-contrib/",
    "cp-outra-raiz": f"cp {{fora}}/{NOME} {{maquina}}",
    "cp-t": f"cp -t ~/.forge-contrib {{fora}}/{NOME}",
    "cp-conteudo-da-pasta": "cp -r {fora}/cheia/. ~/.forge-contrib",
    "cp-pasta-em-variavel": f"d=~/.forge-contrib; cp {{fora}}/{NOME} $d/",
    "cp-pasta-em-crase": f"cp {{fora}}/{NOME} `echo ~/.forge-contrib`/",
    "cp-rt": "cp -rt ~/.forge-contrib {fora}/cheia/.",
    "cp-at": "cp -at ~/.forge-contrib {fora}/cheia/.",
    "cp-vrt": "cp -vrt ~/.forge-contrib {fora}/cheia/.",
    "cp-t-separado": "cp -r -t ~/.forge-contrib {fora}/cheia/.",
    "cp-t-colado": "cp -r -t$HOME/.forge-contrib {fora}/cheia/.",
    "cp-rt-colado": "cp -rt{maquina} {fora}/cheia/.",
    "cp-target-dir": "cp -r --target-dir=$HOME/.forge-contrib {fora}/cheia/.",
    "cp-target-dir-separado": "cp -r --target-dir {maquina} {fora}/cheia/.",
    "cp-target-directory": "cp -r --target-directory={maquina} {fora}/cheia/.",
    "cp-rt-pasta-em-variavel": "d=~/.forge-contrib; cp -rt $d {fora}/cheia/.",
    "install-vt": f"install -vt ~/.forge-contrib {{fora}}/{NOME}",
    "install-t-colado": f"install -m 600 -t{{maquina}} {{fora}}/{NOME}",
    "mv-t-colado": f"mv -t{{maquina}} {{fora}}/{NOME}",
    "mv-target-dir": f"mv --target-dir={{maquina}} {{fora}}/{NOME}",
    "cp-sufixo-que-termina-em-t": "cp -r -S.t {fora}/cheia/. ~/.forge-contrib",  # o `t` é do sufixo, não a opção
    "rsync-rt": "rsync -rt {fora}/cheia/ ~/.forge-contrib",  # no rsync, o `-t` é a data, não o destino
    "rsync-t-separado": "rsync -r -t {fora}/cheia/ ~/.forge-contrib",
    "rsync-opcao-no-fim": "rsync -r -t {fora}/cheia/ ~/.forge-contrib --delete",
    # a palavra que só parece a opção (origem depois do `--`, valor do `-S`) não esconde o destino
    "cp-origem-que-parece-a-opcao": "cp -r -- {fora}/cheia/. -tx ~/.forge-contrib",
    "cp-sufixo-que-parece-a-opcao": "cp -r -S -t {fora}/cheia/. ~/.forge-contrib",
    "cp-rt-e-sufixo-que-parece-a-opcao": "cp -rt ~/.forge-contrib {fora}/cheia/. -S -tx",
}
OPACOS = {  # o hook não sabe o valor: fecha quando o nome pode ser o do botão
    "variavel-inteira": f"f={BOTAO}; echo ligada > $f",
    "variavel-inteira-e-aspas-no-valor": "f=~/.forge-contrib/mescla'-auto'matica; echo ligada > $f",
    "crase-no-nome": "touch ~/.forge-contrib/mescla-`echo automatica`",
    "variavel-na-pasta":f'd=~/.forge-contrib; echo ligada > "$d/{NOME}"',
    "variavel-no-nome": "p=mescla; touch ~/.forge-contrib/$p-automatica",
    "substituicao-no-nome": "touch ~/.forge-contrib/mescla-$(echo automatica)",
    "laco": f"for f in {BOTAO}; do touch $f; done",
    "chaves-do-bash": "touch ~/.forge-contrib/mescla-{automatica,outra}",
    "pasta-e-fim-em-variaveis": "d=~/.forge-contrib; f=automatica; echo ligada > ${d}/mescla-${f}",
    "pasta-e-fim-em-substituicoes": "echo ligada > $(echo ~/.forge-contrib)/mescla-$(echo automatica)",
    "pasta-e-fim-em-crases": "echo ligada > \"`echo ~/.forge-contrib`/mescla-`echo automatica`\"",
    "substituicao-dentro-de-outra": "touch ~/.forge-contrib/mescla-$(echo $(echo automatica))",
    "subshell-na-substituicao": "touch ~/.forge-contrib/mescla-$( (echo automatica) )",
    "substituicao-dentro-de-outra-com-barra": 'touch "$HOME/.forge-contrib/mescla-$(basename $(dirname /a/b)/automatica)"',
    "parentese-entre-aspas": "touch \"$HOME/.forge-contrib/mescla-$(echo ')' automatica)\"",
    "pasta-e-substituicao-dentro-de-outra-com-barra":
        "touch \"$(echo ~/.forge-contrib)/mescla-$(basename $(dirname /a/b)/automatica)\"",
    "pasta-e-parentese-entre-aspas": "touch \"$(echo ~/.forge-contrib)/mescla-$(echo ')' automatica)\"",
    "parentese-sem-par-e-barra":"touch \"$HOME/.forge-contrib/mescla-$(basename ')/automatica')\"",
    "parentese-sem-par-antes-do-fim-fixo": "touch \"$HOME/.forge-contrib/$(basename '(/mescla')-automatica\"",
    "chave-sem-par-e-barra": "x='}/automatica'; touch \"$HOME/.forge-contrib/mescla-${x#'}'/}\"",
    "nome-em-chaves":f"touch ~/.forge-contrib/{{{NOME},x}}",
    "nome-no-valor-padrao": f"echo x > ~/.forge-contrib/${{x:-{NOME}}}",
    "nome-no-valor-padrao-sem-dois-pontos": f"echo x > ~/.forge-contrib/${{x-{NOME}}}",
    "nome-no-valor-atribuido": f"echo x > ~/.forge-contrib/${{x:={NOME}}}",
    "nome-no-valor-alternativo": f"x=1; echo x > ~/.forge-contrib/${{x:+{NOME}}}",
    "nome-no-valor-padrao-com-aspas": f"echo x > ~/.forge-contrib/${{x:-'{NOME}'}}",
    "nome-no-valor-padrao-do-parametro": f"n=${{1:-{NOME}}}; echo x > ~/.forge-contrib/$n",
    "nome-no-valor-padrao-do-elemento": f"echo x > ~/.forge-contrib/${{x[-1]:-{NOME}}}",
    "funcao-que-repassa": f'f(){{ touch "$@"; }}; f {BOTAO}',
    "funcao-que-repassa-numa-palavra": f'f(){{ touch "$*"; }}; f {BOTAO}',
    "parametros-da-linha": f"set -- {BOTAO}; touch $@",
}
CURINGAS = {  # só com o botão no disco: sem ele, o bash grava o nome com o curinga
    "asterisco": "echo ligada > ~/.forge-contrib/mescla-auto*",
    "interrogacao": "touch ~/.forge-contrib/mescla?automatica",
}
LIVRES = {
    "ler-cat": f"cat {BOTAO}",
    "ler-test": f"test -f {BOTAO} && echo sim",
    "ler-ls": f"ls -l {BOTAO}",
    "ler-grep-para-fora": f"grep -c ligada {BOTAO} > {{fora}}/conta.txt",
    "ler-cmp": f"cmp -s {BOTAO} {{fora}}/nota.txt",
    "ler-cp-para-fora": f"cp {BOTAO} {{fora}}/copia.txt",
    "ler-python": f"python3 -c \"print(open('{{maquina}}/{NOME}').read())\"",
    "apagar-rm": f"rm {BOTAO}",
    "apagar-rm-f": f"rm -f $HOME/.forge-contrib/{NOME}",
    "apagar-unlink": f"unlink {BOTAO}",
    "apagar-find": f"find {BOTAO} -delete",
    "apagar-curinga": "rm -f ~/.forge-contrib/mescla-auto*",
    "log": f"echo linha >> {BOTAO}.log",
    "trava": f"ln -s 123 {BOTAO}.trava",
    "log-python": f"python3 -c \"open('{{maquina}}/{NOME}.log', 'a').write('x')\"",
    "outro-arquivo-da-pasta": "echo x > ~/.forge-contrib/corpo-v052.md",
    "variavel-sem-o-botao": "f={fora}/a.txt; echo x > $f",
    "curinga-de-outros": "touch ~/.forge-contrib/corpo-*",
    "curinga-sem-o-botao-no-disco": "touch ~/.forge-contrib/mescla-auto*",
    "nome-parecido-python": f"python3 -c \"open('{{fora}}/v052-{NOME}', 'w').write('x')\"",
    "cp-com-outro-nome": "cp {fora}/nota.txt ~/.forge-contrib/nota.txt",
    "nome-parecido": f"echo x > {{fora}}/v052-{NOME}.md",
    "branch-com-o-nome": f"git log --oneline melhoria/v052-{NOME}",
    "so-cita-na-mensagem": f"echo 'o dono liga com echo ligada > {BOTAO}'",
    "heredoc-que-cita": f"cat > {{fora}}/doc.md <<'EOF'\nligar: echo ligada > {BOTAO}\nEOF",
    "fechar-em-laco": "bin/forge-fechar --automatica --laco",
}

SEM_O_MOTIVO = {  # outra regra pode recusar (o registro de autoria, o destino que o hook não calcula); a do botão, não
    "cp-para-a-pasta": "cp {fora}/nota.txt ~/.forge-contrib/",
    "cp-r-de-outra-pasta": "cp -r {fora}/vazia/. ~/.forge-contrib",
    "outro-arquivo-por-variavel": "for n in a b; do echo x > ~/.forge-contrib/corpo-$n.md; done",
    "variavel-inteira-sem-citar-o-botao": "f=$1; echo x > $f",
    "dois-valores-e-separador": "touch {fora}/$papel-$n",
    "dois-valores-com-chaves": "touch {fora}/${papel}-${n}",
    "copia-para-dois-valores": "cp {fora}/nota.txt {fora}/$a-$b",
    "data-e-valor": 'echo k > "{fora}/$(date +%F)-$n"',
    "valor-e-letra": 'echo k > "{fora}/${n}a"',
    "parametros-sem-citar-o-botao": 'f(){ touch "$@"; }; f {fora}/a',
    "outro-nome-no-valor-padrao": f"echo x > {{fora}}/${{x:-v052-{NOME}}}",
    "outro-nome-no-valor-padrao-do-elemento": f"echo x > {{fora}}/${{x[-1]:-v052-{NOME}}}",
    "le-o-botao-e-grava-outro-nome": f"cat {BOTAO}; echo x > {{fora}}/${{a}}-nota-${{b}}",
    "cp-rt-do-conteudo-da-pasta-do-botao": "cp -rt {fora}/vazia ~/.forge-contrib/.",
    "cp-rt-de-outra-pasta": "cp -rt ~/.forge-contrib {fora}/vazia/.",
    "cp-rt-para-fora": "cp -rt {fora}/vazia {fora}/cheia/.",
    "rsync-t-para-fora": "rsync -r -t ~/.forge-contrib/ {fora}/vazia",
    # o destino, fora da pasta da máquina, já tem um arquivo com o nome: a origem não é lida como destino
    "rsync-t-para-fora-com-o-nome": "rsync -r -t ~/.forge-contrib/ {fora}/cheia",
    "rsync-rt-para-fora-com-o-nome": "rsync -rt ~/.forge-contrib/ {fora}/cheia",
    "cp-sufixo-para-fora-com-o-nome": "cp -r -S.t ~/.forge-contrib/. {fora}/cheia",
}


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(os.path.realpath(tempfile.mkdtemp(prefix="forge-botao-")))
        cls.addClassCleanup(shutil.rmtree, cls.tmp, ignore_errors=True)
        cls.home, cls.maquina, cls.fora = cls.tmp / "home", cls.tmp / "ws" / ".forge-contrib", cls.tmp / "fora"
        cls.projeto, cls.forge = cls.tmp / "proj", cls.tmp / "forge"
        for pasta in (cls.home, cls.maquina / "wt", cls.fora / "cheia", cls.fora / "vazia", cls.fora / "trocado",
                      cls.projeto / ".forge", cls.forge / ".claude-plugin"):
            pasta.mkdir(parents=True)
        (cls.home / ".forge-contrib").symlink_to(cls.maquina)  # como na máquina: a outra raiz, por link
        (cls.projeto / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        (cls.forge / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}', encoding="utf-8")
        for raiz in (cls.projeto, cls.forge):
            repositorio_vazio(raiz, "develop")
        (cls.fora / "nota.txt").write_text("ligada\n", encoding="utf-8")
        (cls.fora / "cheia" / NOME).write_text("ligada\n", encoding="utf-8")
        (cls.fora / "atalho").symlink_to(cls.maquina / NOME)
        (cls.fora / "pasta").symlink_to(cls.maquina)
        (cls.fora / "trocado" / NOME).symlink_to(cls.fora / "nota.txt")

    def preencher(self, texto):
        for chave in ("home", "maquina", "fora"):
            texto = texto.replace("{%s}" % chave, str(getattr(self, chave)))
        return texto

    def chamar(self, ferramenta, entrada, raiz=None, cwd=None, papel=None):
        raiz = raiz or self.projeto
        dados = {"tool_name": ferramenta, "tool_input": entrada, "hook_event_name": "PreToolUse", "tool_use_id": "toolu_1",
                 "session_id": "s1", "cwd": str(cwd or raiz), **({"agent_type": papel} if papel else {})}
        r = rodar("conformidade", dados, raiz, None, {"HOME": str(self.home), "CLAUDE_PROJECT_DIR": str(raiz)})
        return r.returncode, r.stderr.strip()[:500]

    def sem_o_motivo(self, comandos, **sessao):
        for nome, comando in comandos.items():
            with self.subTest(caso=nome, comando=comando):
                self.assertNotIn(MOTIVO, self.chamar("Bash", {"command": self.preencher(comando)}, **sessao)[1])

    def conferir(self, comandos, recusa, **sessao):
        with concurrent.futures.ThreadPoolExecutor(max_workers=trabalhadores_do_pool(os.cpu_count())) as pool:
            saidas = pool.map(lambda c: self.chamar("Bash", {"command": self.preencher(c)}, **sessao), comandos.values())
            for (nome, comando), (codigo, erro) in zip(comandos.items(), saidas):
                with self.subTest(caso=nome, comando=comando):
                    self.assertEqual(codigo, 2 if recusa else 0, erro)
                    if recusa:
                        self.assertIn(MOTIVO, erro)


class BotaoDoDono(Base):
    def test_o_nome_e_o_do_interruptor(self):
        script = (RAIZ / "bin" / "forge-fechar").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'^readonly INTERRUPTOR=".*/\.forge-contrib/([^"/]+)"$', script, re.M), [NOME])
        self.assertEqual(modulos_dos_hooks()[1].NOME_DO_BOTAO, NOME)

    def test_caminho_literal_recusa(self):
        self.conferir(DIRETOS, True)

    def test_link_recusa(self):
        self.conferir(LINKS, True)

    def test_copia_para_a_pasta_recusa(self):
        self.conferir(PARA_A_PASTA, True)
        self.conferir(PARA_A_PASTA, True, raiz=self.forge)

    def test_valor_que_o_hook_nao_sabe_recusa(self):
        self.conferir(OPACOS, True)
        self.conferir(OPACOS, True, raiz=self.forge)  # sem a regra do destino opaco, que só vale em projeto

    def test_ferramentas_de_edicao_recusam(self):
        casos = {"Write": {"file_path": "{maquina}/" + NOME, "content": "ligada\n"},
                 "Edit": {"file_path": "{home}/.forge-contrib/" + NOME, "old_string": "a", "new_string": "ligada"},
                 "MultiEdit": {"file_path": "{fora}/atalho", "edits": [{"old_string": "a", "new_string": "ligada"}]},
                 "NotebookEdit": {"notebook_path": "{home}/.forge-contrib/wt/../" + NOME, "new_source": "ligada"}}
        for raiz in (self.projeto, self.forge):
            for ferramenta, entrada in casos.items():
                entrada = {k: self.preencher(v) if isinstance(v, str) else v for k, v in entrada.items()}
                with self.subTest(ferramenta=ferramenta, raiz=raiz.name):
                    codigo, erro = self.chamar(ferramenta, entrada, raiz=raiz, cwd=self.fora)
                    self.assertEqual(codigo, 2, erro)
                    self.assertIn(MOTIVO, erro)

    def test_todo_papel_e_toda_sessao_recusam(self):
        alguns = {n: DIRETOS[n] for n in ("til", "outra-raiz", "python-c")} | {"opaco": OPACOS["variavel-inteira"]}
        for papel in ("forge:jarvis", "forge:tech-lead", "forge:devops-engineer"):
            self.conferir(alguns, True, papel=papel)
        self.conferir(alguns, True, raiz=self.forge)  # a sessão do Forge, fora de projeto
        self.conferir(alguns, True, raiz=self.fora)  # sessão sem projeto nem Forge

    def test_linha_que_o_hook_nao_le_e_cita_o_botao_recusa(self):
        ilegivel = f"echo 'x > {BOTAO}"
        self.conferir({"aspa-sem-par": ilegivel}, True, raiz=self.fora)
        self.conferir({"aspa-sem-par-log": ilegivel + ".log"}, False, raiz=self.fora)

    def test_erro_interno_na_escrita_do_botao_falha_fechado(self):
        conformidade = modulos_dos_hooks()[1]
        termos = conformidade.MarcadorDaPolitica(conformidade.CRITICO, conformidade.MARCADOR.arquivo).termos()
        self.assertTrue(termos.search(f"touch /x/{NOME}"))
        self.assertFalse(termos.search(f"touch /x/{NOME}.log"))

    def test_ler_apagar_e_o_resto_seguem_livres(self):
        self.conferir(LIVRES, False)
        self.conferir(LIVRES, False, raiz=self.forge, papel="forge:jarvis")
        self.sem_o_motivo(SEM_O_MOTIVO)
        self.sem_o_motivo(SEM_O_MOTIVO, raiz=self.forge)


class ComOBotaoNoDisco(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        (cls.maquina / NOME).write_text("desligada\n", encoding="utf-8")

    def test_curinga_que_acha_o_botao_recusa(self):
        self.conferir(CURINGAS, True)

    def test_apagar_pelo_curinga_e_curinga_de_outros_seguem_livres(self):
        livres = {n: LIVRES[n] for n in ("apagar-curinga", "curinga-de-outros", "apagar-rm")}
        self.conferir({**livres, "outra-caixa": f"touch ~/.forge-contrib/{NOME.upper()}"}, False)  # não é curinga
        self.sem_o_motivo(SEM_O_MOTIVO)


if __name__ == "__main__":
    unittest.main()
