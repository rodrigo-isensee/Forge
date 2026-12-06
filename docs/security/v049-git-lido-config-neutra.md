---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-config-neutra
commit: 1c0b192844044ed776dec30d32c696f609a0c28f
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-06
---
# Review de segurança: v049 (PR 1283, git_lido com config neutra, E1.733)

Escopo: o diff `17c9e53d..1c0b1928` (`bin/forge_pareceres.py`, arquivo protegido, 2 linhas em `git_lido`; teste `GitLidoConfigNeutra`; mutantes em `tests/mutantes/v049-git-lido-config-neutra.json` e o ajuste da guarda das GIT_* herdadas em `tests/mutantes/v0481-f1p2-c2b-3.json`; fragmento do changelog). Afrouxa regra: não.

## Gatilhos
Gatilhos: arquivo protegido (`bin/forge_pareceres.py`), git lido fora do sandbox pelo publicar e pela lista fechada (C2b).

## Achados
- A1 (bloqueante) bin/forge_pareceres.py:322 · GIT_CONFIG_GLOBAL=/dev/null e GIT_CONFIG_NOSYSTEM=1 apagam também o credential.helper do usuário (S1): em origin https privado, ls-remote e fetch da lista_fechada (:341, :344) falham sem credencial e caem no ref local, que o agente do sandbox grava (M10.1)

## Sondas
- S1 · git_lido(repo, "credential", "fill") com stdin "protocol=https host=github.com" e HOME com ~/.gitconfig de credential.helper que responde password=SONDA · espera: senha entregue, como na base 17c9e53d (rc 0) · obtido: rc 128, nenhuma senha (base: rc 0, senha entregue)

## Detalhe dos achados
**A1.** Evidência: `bin/forge_pareceres.py:322-323` (as duas linhas novas); consumidores em `bin/forge_pareceres.py:341` (`ls-remote origin refs/heads/develop`), `:344` (`fetch origin develop`) e `:348` (o ref local `refs/remotes/origin/develop` quando o ls-remote volta vazio). O `credential.helper` do `gh auth setup-git` mora na config global (é o caso desta estação); sem ele, um repositório privado por https não responde ao ls-remote, e o "sem rede" do M10.1 vira "sempre" nesses projetos, sem aviso. Caminho de ataque: com a lista fechada ativa (C5a; hoje ela não existe na develop, logo é latente), um agente no sandbox de um projeto privado com `.git/config` protegido (ADR 0009) ainda grava refs (`git update-ref refs/remotes/origin/develop <commit forjado>`); a lista lida é a dele (sem o arquivo: dormente; ou com o número do PR dele: vale o arquivo), e o status publicado deixa de valer para o PR. Antes desta mudança o mesmo desvio pedia rede fora, que o agente não comanda. Severidade: média (latente até o C5a, mas quebra em silêncio a falha fechada do M10.1). Correção mínima: manter neutra a config global e a de sistema e repassar só as chaves `credential.*` delas (lidas uma vez com `git config --global --get-regexp '^credential\.'` e `--system`, sem `--includes`, e passadas como `-c` ao lado de `SEM_CONFIG_DA_COPIA`); `credential.*` não muda a URL lida, então o `insteadOf` segue fora. Teste: helper na config global segue respondendo ao `credential fill` do `git_lido`, e o `insteadOf` na mesma config segue sem desviar o `origin`. Alternativa: ls-remote com rc diferente de 0 por falta de credencial vira Recusa, sem cair no ref local (decisão de desenho do M10.1, do arquiteto). Esforço: P. Dono: `tech-lead` (autor do PR).

**Vetores sondados que a mudança fecha ou que já estavam fechados** (rodados em `repositorio_do_remoto` no head 1c0b1928 e na base 17c9e53d, `insteadOf` para outro dono; resultado no head: `origin` lido intacto em todos):
- `GIT_CONFIG_COUNT`/`GIT_CONFIG_KEY_0`/`GIT_CONFIG_VALUE_0`, `GIT_CONFIG_PARAMETERS`, `GIT_DIR` para outro repositório, `GIT_CONFIG`, `GIT_CONFIG_SYSTEM` direto: já fechados na base pelo filtro das `GIT_*` herdadas (`:321`); seguem fechados.
- `XDG_CONFIG_HOME/git/config` com `insteadOf`: desviava na base, fechado no head (o `GIT_CONFIG_GLOBAL` cobre também o arquivo XDG). Não há teste dele; recomendação ao autor: um caso a mais em `GitLidoConfigNeutra` (o mutante da linha do `GIT_CONFIG_GLOBAL` já o cobriria).
- `include.path` em `~/.gitconfig`: desviava na base, fechado no head.
- `GIT_CONFIG_NOSYSTEM=1` vence `GIT_CONFIG_SYSTEM` exportado por um `git` intermediário (o teste do autor prova); conferido.

**Fora do delta (pré-existente, viram cartão, não bloqueiam; G1.2):**
- `include.path` ou `url.<x>.insteadOf` na config do repositório desviam o `origin` lido (no head e na base). Nas cópias em `~/.forge-contrib/wt/` o `.git/config` é gravável pelo sandbox (conferido nesta cópia), mas quem o grava já troca o `origin` direto; a defesa é a conferência do PR contra o repositório do `origin` em `pr_aberto`. Cartão proposto: GIT-LIDO-CONFIG-DO-REPO, avaliar ler o `origin` com `--file .git/config --no-includes` ou conferir o repositório do PR por fonte que não seja a config da cópia. Dono: `software-architect`.
- `git` falso no PATH responde o que quiser (no head e na base). Não explorável do sandbox: nenhum diretório do PATH é gravável nesta sessão (conferido); fica como nota, sem cartão.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Teste do autor e da lista fechada rodados nesta cópia: `GitLidoConfigNeutra` e `ListaFechada`, 16 testes OK. CI do PR 1283 pendente no momento da revisão (head remoto 783625c2: bateria e instalação pendentes); o parecer reprova pelo A1, independente do CI. Ferramentas: sondas locais com a biblioteca padrão e o git do PATH; nenhuma ferramenta externa usada nem faltante para este escopo.
