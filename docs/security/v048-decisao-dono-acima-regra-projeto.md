---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-decisao-dono-acima-regra-projeto
commit: 209238429f5e3129681d1bd0dc687ef06ed5c75a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1084, E14.927, 1ª rodada)

Diff lido: `31fd608c...20923842` (dois commits): `docs/regras/R-DECISAO.md`, `skills/falar-com-o-dono/pergunta-pendente.md`, `tests/config.json`, `tests/test_decisao_dono_acima_projeto.py`, `tests/mutantes/v048-decisao-dono-acima.json` e o fragmento do changelog.

## Gatilhos
Gatilhos: controle do Forge (regra com ID `R-DECISAO` muda a precedência entre a decisão do dono e as regras).

## Resumo
- ci: 209238429f5e3129681d1bd0dc687ef06ed5c75a verde
- `gh pr checks 1084`: suíte 1/5 a 5/5, bateria, catraca, instalação, teto de pulados e árvore provada passaram; só `bateria (espera parecer)` pendente, à espera dos pareceres. Head do PR igual ao Revisar-sha.
- Limite pedido pelo dono conferido: `docs/regras/R-DECISAO.md:14` diz que a decisão explícita do dono vence só a regra do projeto (`praticas.md`, ADR), gravada no pedido como exceção com data, e "nunca mais que regra com ID, `R-SEGURANCA` ou `R-MAIN`". Não passa por cima de nenhuma regra com ID.
- Coerência com os vetos que já existiam: exceção a regra continua indo ao usuário (`R-DECISAO.md:13`), fora do teste de bloqueante (`:22`) e não delegável por "tanto faz" (`:27`, com `R-CONFORMIDADE`). Logo, só o dono abre a exceção, de forma explícita e gravada. Agente nenhum a infere.
- `R-SEGURANCA` intacta: risco aceito continua exigindo o aceite escrito à mão em `docs/security/aceites/` (`R-SEGURANCA.md:13`). Uma exceção gravada no pedido não substitui esse aceite, porque `R-SEGURANCA` está fora do alcance da exceção. `R-MAIN` também está fora: o merge na main continua sendo do usuário.
- Proteção do texto: os dois trechos estão em `invariantes` (`tests/config.json:738-739`). O teste novo, rodado na cópia de revisão, passou (2 testes OK). Os mutantes M1 (vence qualquer regra), M2 (sem data) e M3 (o limite sai) apontam para esse teste.
- Compactação do restante da regra (redação de "Uma por vez", "Decisão ruim", "Corte de escopo" e do complemento): só reescrita, sem vetos a menos. A "Decisão óbvia" foi para `skills/falar-com-o-dono/pergunta-pendente.md:9`. O controle dela está na ferramenta (`forge-check decisoes registrar` e o `.githooks/commit-msg`), não no texto, então não perde garantia.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Observação sem caminho de ataque: uma ADR do projeto pode carregar um requisito de segurança. A exceção do dono a essa ADR é aceite de risco, que é dele. Com gatilho, o parecer `R-SEGURANCA` e o aceite à mão continuam exigidos, então nada passa calado.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, `gh pr checks`, a suíte nova pela biblioteca padrão. Varredura de segredos não se aplica (o diff só tem texto de regra e teste).
