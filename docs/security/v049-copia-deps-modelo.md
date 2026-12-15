---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-deps-modelo
commit: 992cbf0612a1b67656537a8b37bfd922a6d56ca2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (E1.2423, PR 1535, corte C6a do COPIA-LEVE-DISCO), revalidação

Gatilhos: controles do Forge (`bin/forge-copia`, `bin/forge-init`), dependência de terceiros reaproveitada entre cópias, remoção de pasta, git sobre pasta que o agente escreve.

- ci: 992cbf0612a1b67656537a8b37bfd922a6d56ca2 verde

## Delta lido
`forge-check parecer delta` de 331c11b0..992cbf06, no domínio: `bin/forge-copia` (`modelo_valido` recusa `.` e `..` na config, `resumo` por blocos com `O_NOFOLLOW`, `locais` com o importador, `sem_sobra`) e `bin/forge-init:232`. Rodei `tests/test_forge_copia_deps.py` no Revisar-sha: 24 testes, OK. A rodada anterior fica no git (7c437262).

## Achados anteriores
- A1 (link do lockfile resolvido pela raiz): **fechado**. `bin/forge-copia:343` junta o `link:` à pasta do importador. Sondas de novo em `locais()`: S1 (`apps/web` com `link:../lib`) dá `['apps/lib']`, antes `None`; S2 (`apps` com `link:lib`) dá `['apps/lib']`, antes `['lib']`. Variantes: importador entre aspas e linhas CRLF dão `['apps/lib']`; importador `../..` ou absoluto, `link:` absoluto, `link:../..` e importador que é link para fora dão `None` (a chave é recusada); chave de topo depois de `importers:` fecha o bloco. Teste: o do link do importador em `tests/test_forge_copia_deps.py` (linha 34 do diff do delta).
- A2 (`.forge/deps/` e `.forge/wt/` versionáveis): **fechado**. `bin/forge-init:232` os soma aos `ignorados` nos dois ramos (`.gitignore` e `info/exclude`). Teste: `test_modelos_de_dependencias_e_copias_ficam_fora_do_git` (`git check-ignore`).

## Achados
- A3 (recomendado) bin/forge-copia:441 · não explorável: o rmtree da sobra segue a pasta do lockfile se ela virar link depois do `achar_lockfile` (sonda S3: apagou `<fora>/<pasta>.novo`); o `git ls-files` dá rc 0 e nada. Só apaga um `<pasta>.novo`, com os direitos de quem roda; sem ganho.
- A4 (recomendado) bin/forge-copia:353 · não explorável: o `file:` sob importador aninhado é lido da raiz, mas o specifier cru é relativo ao importador; `file:../../b` em `apps/web` recusa a chave (`None`). Falha segura: perde o ganho; a linha `version:`, da raiz, mantém a árvore certa.

## Sondas

## Detalhe dos achados
**A3** · evidência: `bin/forge-copia:436-442`; o `sem_sobra` chama `git ls-files -- <pasta>/<nome>.novo` e, com saída vazia, `shutil.rmtree`. Sonda S3 local: cópia com `p -> <fora>` (link), `sem_sobra(topo, "<topo>/p/<nome>.novo")` deu `True` e apagou `<fora>/<nome>.novo`; o `.novo` que é ele próprio link fica (rmtree recusa) e o versionado fica, inclusive com `[` no nome da pasta. · caminho de ataque: exige um processo que troque a subpasta do lockfile por link entre o `achar_lockfile` e o `sem_sobra`, numa cópia recém-criada; o efeito se limita a apagar uma pasta com o nome `<pasta do modelo>.novo` onde o link apontar, com os direitos de quem roda o `forge-copia`. Quem consegue trocar a pasta já apaga o que quiser nela. · severidade: informativa. · correção mínima: no `sem_sobra`, conferir `os.path.realpath(os.path.dirname(novo)) == os.path.dirname(novo)` antes do rmtree (ou abrir a pasta com `O_NOFOLLOW|O_DIRECTORY` e passar `dir_fd`). · esforço: P · dono: `tech-lead`.

**A4** · evidência: `bin/forge-copia:353` usa o importador só para `link:`; o `file:` sempre vale da pasta do lockfile. No lockfile da stack, a linha `specifier:` repete o texto cru do manifesto, relativo ao importador, e a `version:` do `file:` vem relativa à raiz. · caminho de ataque: nenhum. Ou o specifier sai da cópia e a chave é recusada (a cópia instala a própria), ou cai noutra pasta versionada e entra uma árvore a mais na chave, que só a deixa mais sensível; a árvore certa sempre entra pela `version:`. · severidade: informativa. · correção mínima: resolver o `file:` da linha `specifier:` pelo importador, como o `link:`, ou ignorar a `specifier:` e ler só a `version:`. · esforço: P · dono: `tech-lead`.

Fica para o C7, como antes: a recusa de link do modelo que sai da cópia e a migração dos `ignorados` novos para os projetos já iniciados (o `forge-init` só cobre o projeto novo ou reiniciado).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, leitura do diff, `tests/test_forge_copia_deps.py` no Revisar-sha, sondas locais em `locais()` e `sem_sobra()` (sem rede, em pasta temporária), `gh pr checks 1535` e `gh run view` do CI do Revisar-sha.
