---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-git-objetos-vazios
commit: 56596b739fc50c0413fe7e4cf274e633c33af0fb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (objetos vazios do .git só pelo dono, PR 1108, revalidação da volta 1)

E14.1171. Delta lido (`forge-check parecer delta`, `87283f6a..56596b73`), no domínio: `bin/forge_versoes.py` (`dentro_do_claude` com `bwrap` no ancestral e no pid 1) e `hooks/conformidade.py` (`link_em_protegido`/`origem_so_generica` comparam pela regra `.git/`, com o `OBJETO_DO_GIT` junto). Fora do domínio, lidos só para a sonda: `tests/sem_claude_ancestral.py` e `tests/test_doutor_objetos_vazios.py`.

- ci: 56596b739fc50c0413fe7e4cf274e633c33af0fb verde

## Gatilhos
Gatilhos: hook do controle (conformidade), remoção de arquivo no `.git`, afrouxamento de regra (R-CONFORMIDADE, `.git/`).

## Achados
- A2 (recomendado) hooks/conformidade.py:2179 · `ln`/`cp -l` com origem `"$(git rev-parse --git-dir)"/objects/<obj>` não é leitura: o link físico é um nome livre gravável do objeto. Reproduzido: troquei o conteúdo de um blob e `git cat-file -p` mostrou o novo. Igual na base; o teste da linha 74 o fixa.

## Detalhe dos achados
**A1 da rodada anterior: resolvido.** `bin/forge_versoes.py:551` (ancestral `bwrap`) e `:554` (pid 1 `bwrap`, lido à parte). Sondas nesta sessão (sandbox ligado, `/proc/1/comm` = `bwrap`), num repositório descartável em `/tmp/claude-0/sonda253/repo` com um objeto de 0 byte em `.git/objects/ab/`, rodando o `bin/forge-doutor` desta cópia:
- `printf 's\ns\ns\ns\ns\ns\n' | env -u CLAUDECODE -u CLAUDE_CODE_ENTRYPOINT python3 -c "import pty;pty.spawn(['python3','<cópia>/bin/forge-doutor','<repo>'])"` → só o aviso "rode `forge doutor` no seu terminal, fora do Claude"; objeto intacto (na rodada anterior, apagava).
- `dentro_do_claude()` sem as duas variáveis: `True` direto, com `setsid -w`, com `setsid -f` (órfão, ppid 1 = bwrap), com `nohup` e com `exec -a outro` (o nome do pai não importa: o pid 1 decide).
- Escrita em `/proc/1/comm`: `Invalid argument` (o pid 1 não se renomeia). `/proc` ilegível ou outro pid 1: `unshare -rpf --mount-proc`, `unshare -rm` com tmpfs no `/proc` e `bwrap` aninhado falham com `Operation not permitted` no sandbox; o agente não corta a leitura do pid 1.
- Resíduo já declarado na docstring (dissuasão, não fronteira): código arbitrário troca a função. Exemplo concreto: `tests/sem_claude_ancestral.py:63` (o arquivo vai no cache do plugin) agora corta o pid 1; rodado num pty com `env -u` e `--ate <pid do pty>`, apagou o objeto. Não é canal novo (um `python3 -c` que troque `dentro_do_claude` faz o mesmo, e `bash <arquivo>.sh` já não é modelado pelo hook), por isso não vira achado. Efeito do lado seguro: o dono num terminal de um app em `bwrap` (Flatpak) também fica "dentro" e não conserta.

**A2.** Evidência: `hooks/conformidade.py:2179` e `:2184` põem o `OBJETO_DO_GIT` em `generico`, e `origens_do_rev_parse` (`:2195-2205`) libera a origem do `ln` que vem de `git rev-parse` quando só a regra `.git/` a pega; `tests/test_doutor_objetos_vazios.py:74` espera saída 0. Sondas (hook da base `df18e74d` e do head, papel `forge:tech-lead`): `ln`, `ln -s`, `cp -l` e `ln .../c*` com origem em `objects/` saem 0 nos dois; destino em `objects/` (direto, `-t`, `--target-directory=`, pasta, `-f`), `.git/objects/...` literal, `config`, `hooks/`, `forge/` e `..` até eles saem 2 nos dois. O delta não abre nada em relação à base, mas a liberação é de escrita, não de leitura: `ln "$(git rev-parse --git-dir)"/objects/fc/<38> h2` seguido de gravar em `h2` um blob zlib com outro conteúdo, e `git cat-file -p fc31e91b…` devolveu o conteúdo novo (arquivo `0444`, mas o processo é root; com dono comum, `chmod` no alias muda o mesmo inode).

Caminho de ataque: um agente com Bash adultera objetos do repositório local (blob, árvore ou commit) sem comando do git, contra a regra `.git/` e contra o próprio texto do `OBJETO_DO_GIT` ("só os comandos do git o alteram"). Ganho limitado: a leitura normal do git não confere o hash, mas o `fsck` acusa e o `push` não leva a troca ao remoto (o receptor recalcula o hash). Severidade: baixa. Explorável (reproduzido acima), por isso sem `não explorável:`.

Correção mínima (esforço P, dono: o autor do PR, `forge:tech-lead`): em `link_em_protegido`, não liberar a origem que cai em `.git/objects/` (tirar o `OBJETO_DO_GIT` da tupla `generico` em `:2179`; em `origem_so_generica`, um nome do curinga que caia em `objects/` também não libera), recusando com o texto da regra `.git/` e não com o do doutor (o incômodo de texto que o review A1 apontou); inverter `tests/test_doutor_objetos_vazios.py:74` para saída 2 com `ln`, `ln -s`, `cp -l` e o curinga `c*`. Isso desfaz uma liberação que o review A1 pediu por paridade com a base (volta 3 da E20.29, v046), cuja premissa era "ler do `.git` para fora"; para `objects/` a premissa não vale. Nenhum fluxo legítimo do Forge liga objeto do git à mão (o git faz os próprios links). Os dois pareceres divergem aqui: cabe ao Jarvis levar a escolha ao autor com este detalhe.

O que foi conferido sem achado: as recusas de destino em `objects/` e das regras específicas seguem iguais à base (sondas acima); `rm` e `find -delete` em `objects/` pelo `rev-parse` saem 2 nos dois.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Provas: `python3 -m unittest tests.test_doutor_objetos_vazios` no head (15 testes, OK); sondas acima, apagadas ao fim. CI do head: run 46709525577 (CI) success; o check `catraca` espera o rótulo do dono. Ferramentas de varredura de segredos e SAST: ausentes do PATH (lacuna; o delta não traz segredo nem configuração).
