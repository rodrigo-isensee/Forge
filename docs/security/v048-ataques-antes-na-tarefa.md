---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-ataques-antes-na-tarefa
commit: 7aae99b6330a6815b0aea873f793908f5ff9e078
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1089, revalidação da volta 1, E14.987)

Delta lido (`forge-check parecer delta`, docs/regras/R-REVIEW.md:17): `79b9616e..7aae99b6`, no domínio skills/briefs-e-conferencia/SKILL.md, tests/config.json e as duas fixtures novas em tests/hooks/conformidade/ (brief-contrib-security-engineer-write-bloqueia.json e -edit-bloqueia.json); changelog.d/ fica fora. A rodada anterior está no git (12c4ce52, 0754852c).

- ci: 7aae99b6330a6815b0aea873f793908f5ff9e078 verde

## Gatilhos
Gatilhos: controles do Forge (tests/config.json, fixtures do hook conformidade)

## Detalhe dos achados
**A1 (bloqueante, rodada anterior): resolvido.** skills/briefs-e-conferencia/SKILL.md:12 agora diz que a `security-engineer` entrega os ataques (até 3 linhas) e o Jarvis os põe no brief antes do selo. Exequível com o hook atual: hooks/conformidade.json:69-71 (não tocado) dá as pastas de briefs só ao jarvis, que é quem passa a escrever. As fixtures novas fixam a recusa à security-engineer; rodei as duas pelo corpus (`test_hooks.Fixture` e `executar_fixture`): com forge:security-engineer, codigo=2 e "é do jarvis" (Write e Edit); com forge:jarvis, a mesma entrada dá codigo=0. A ordem "antes do selo" bate com o passo 3 (`forge-check brief selar`) e com o "Brief editado pede selo novo" (SKILL.md:14).

Nada afrouxou: o invariante em tests/config.json:278 foi trocado, não removido (mesma contagem), e casa com a frase nova (SKILL.md:12). O alcance é o mesmo ("Com gatilho de `R-SEGURANCA`" no lugar de "Tarefa em algo protegido (gatilho de `R-SEGURANCA`)"), e o momento ficou mais preciso (antes do selo). As outras trocas do delta (SKILL.md:13, 16, 20) só reescrevem texto: "corrija o apontado" virou "corrija", sem mudar o reprovado que barra; "crie a sua antes de delegar" explicita o antes; o conferente segue opcional e só de leitura. O portão final segue em R-SEGURANCA e R-REVIEW (docs/regras/R-REVIEW.md:16), fora do delta.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do delta, as duas fixtures novas rodadas pelo corpus do hook (com o controle positivo do jarvis) e `gh run list --commit` e `gh pr checks 1089` para o CI; varredura de segredo não se aplica (só texto de processo e fixtures).
