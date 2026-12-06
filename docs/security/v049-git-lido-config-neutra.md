---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-config-neutra
commit: 4a6600c677adbac45451fc0f99cd7c7f4d3c5f2f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-06
---
# Review de segurança: v049 (PR 1283, git_lido com config neutra, revalidação E1.742)

Volta por delta (R-REVIEW): `forge-check parecer delta` de `1c0b1928..4a6600c6`; no domínio só `bin/forge_pareceres.py` (`config_repassada` nova e o uso dela em `git_lido`, :317-340). A rodada anterior (reprovada no head 1c0b1928) fica no git. Afrouxa regra: não.

## Gatilhos
Gatilhos: arquivo protegido (`bin/forge_pareceres.py`), git lido fora do sandbox pelo publicar e pela lista fechada (C2b).

## Sondas
- S1 · git_lido(repo, "credential", "fill") com stdin de protocolo https e host github.com e um ~/.gitconfig cujo credential.helper responde a senha SONDA · espera: senha SONDA entregue (rc 0) · obtido: rc 0, senha SONDA entregue (no head 1c0b1928: rc 128)

## Detalhe dos achados
**A1 (bloqueante na rodada anterior): resolvido.** `config_repassada` (`bin/forge_pareceres.py:317-327`) lê só `credential.*` e `safe.directory` da config de sistema e da global (`--no-includes`, `-z`) e as passa em `GIT_CONFIG_KEY_<n>`, mantendo `GIT_CONFIG_GLOBAL=/dev/null` e `GIT_CONFIG_NOSYSTEM=1` (:337). Sondas no head 4a6600c6, num `.gitconfig` com `credential.helper`, `credential.<url>.username`, `url.<x>.insteadOf`, `include.path` para um arquivo com outro `insteadOf`, e `insteadOf` no arquivo XDG: S1 entrega a credencial; o `origin` lido segue intacto (`ls-remote --get-url origin`); nenhuma chave `url.*` visível; repassadas só as 3 chaves esperadas. Com isso o ls-remote e o fetch da lista fechada voltam a ter credencial em origin https privado e não caem em silêncio no ref local (M10.1).

**Superfície nova conferida (sem achado):**
- `git config --system/--global` roda na cópia sem `SEM_CONFIG_DA_COPIA`: sondado com `core.fsmonitor`, `core.pager`, `core.hooksPath` e `include.path` (com `credential.helper` de comando) na config da cópia; nada executou e nada foi repassado (a config do repositório não entra em `--global`).
- Valores vão em variável de ambiente, sem reinterpretação: chave ou valor com quebra de linha não injeta outra chave; a regex é ancorada (`^(credential\..*|safe\.directory)$`) e não casa `url.*` nem `include.*`.
- Falha do `git config` (sem `git`, tempo esgotado) cai no `except` que já devolve (128, "") (:339-340).
- `credential.helper` vindo só de arquivo incluído na config global deixa de valer (o `--no-includes` é de desenho, AR-3): nesse caso raro o ls-remote volta a falhar como no A1; nota ao arquiteto, sem achado (o helper do `gh auth setup-git` grava direto no `~/.gitconfig`). A alternativa do parecer anterior (ls-remote sem credencial vira Recusa, não ref local) fecharia também esse caso; decisão de desenho do M10.1.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Testes `GitLidoConfigNeutra` e `ListaFechada` nesta cópia: 18 OK. CI do PR 1283 no head 4a6600c6: `bateria (passos)` vermelha só pelo detector de segredos na linha da sonda S1 do parecer anterior, que esta regravação tira; o veredito final lê o CI do head do commit deste parecer. Ferramentas: sondas locais com a biblioteca padrão e o git do PATH; nenhuma ferramenta externa usada nem faltante para este escopo.
