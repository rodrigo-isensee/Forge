---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-reabrir-gh-token
commit: 37e2a75d4f354f5a6f8d8619ec86644a009e2dbb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (E1.293, entrega do E1.286)

Escopo: `git diff b37f63f1..37e2a75d` (README.md, changelog.d, scripts/jarvis-forge, scripts/preparar-estacao.sh, skills/falar-com-o-dono/nao-trava.md, templates/projeto/CLAUDE.md). Só texto de orientação; nenhum comando novo é executado pelos scripts.

## Gatilhos
Gatilhos: credencial (GH_TOKEN) na orientação ao dono, scripts/preparar-estacao.sh (sensível da catraca)

## Achados
- A1 (recomendado) scripts/preparar-estacao.sh:857 · A orientação não diz de qual conta vem o `gh auth token`; com o gh logado na conta do dono, o token dele (sem o teto Write e sem Admin do bot, ADR 0009) vai ao ambiente de todo subprocesso da sessão. Uma frase: o gh logado na conta do bot.

## Sondas

## Detalhe dos achados
Os três pontos do brief:
1. **O comando não expõe o token.** O texto orientado é o literal `export GH_TOKEN="$(gh auth token)"`: o valor nunca é ecoado, não vai a arquivo e o histórico do shell guarda só o literal com a substituição, não o valor. Nos avisos do `jarvis-forge` e no heredoc do `preparar-estacao.sh` a substituição não roda (provas abaixo).
2. **O escape nos avisos do jarvis-forge impede execução.** scripts/jarvis-forge:135, :147 e :154 usam `\"\$(gh auth token)\"` dentro de aspas duplas: `\$` impede a substituição de comando. Sonda: cada linha extraída e executada com um `gh` falso no PATH que cria um arquivo-marca e imprime um valor; saída com o literal `$(gh auth token)`, sem o valor e sem o arquivo-marca. scripts/preparar-estacao.sh:855 abre o heredoc com `<<'FIM'` (delimitador entre aspas), então nada se expande; mesma sonda, sem execução. `shellcheck` nos dois scripts: rc=0.
3. **Nada afrouxa regra com ID.** Nenhum arquivo de `docs/regras/`, `tests/config.json`, hook ou configuração do sandbox foi tocado; o `denyRead` de `~/.config/gh` segue.

A1, em prosa. Evidência: scripts/preparar-estacao.sh:857, README.md:37 e :47, skills/falar-com-o-dono/nao-trava.md:16, templates/projeto/CLAUDE.md:11. Caminho de ataque: o ADR 0009 (etapa 2) faz os agentes usarem só o token do bot (papel Write, sem Admin) e deixa `~/.config/gh` ilegível ao Bash justamente para a credencial do dono não chegar aos agentes. O export lê essa credencial fora do sandbox e a põe no ambiente da sessão; se o gh estiver logado na conta do dono, um script de dependência de projeto ou um conteúdo injetado que leia o ambiente obtém o token do dono, com escopos acima do bot (por exemplo administração do repositório), e pode usá-lo pela rede liberada ao GitHub. O mecanismo (token no ambiente) já existe com o token do bot; o delta é só a conta. Severidade: média. Correção mínima (texto, nos cinco pontos citados): dizer que o `gh` da estação fica logado na conta do bot (`docs/token-dos-agentes.md`), ou trocar a orientação pelo token do bot. Esforço: P. Dono: devops-engineer (autor do E1.286). Se a ordem do dono quiser de propósito o token da conta dele, é risco a aceitar por ele (`R-DECISAO`, `R-SEGURANCA`), pelo Jarvis.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Testes: cito o PQ do review (docs/reviews/v049-reabrir-gh-token.md, `suíte: 37e2a75d rc=0 módulos=test_jarvis_nucleo,test_orcamento_instrucao`); sem PR, a suíte inteira fica para o CI, que este parecer não afirma verde. Ferramentas: `shellcheck` e sondas locais com `gh` falso; varredura de segredos fora do escopo (diff só de texto, sem valor de credencial).
