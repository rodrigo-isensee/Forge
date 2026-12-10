---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-constituicao-mock
commit: c5ada76e358cc3ec9a541516f59188264002ee18
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (constituição: mock no contrato mudado, PR 1317, E1.945)

Gatilhos: controle do Forge (mapa de `bin/forge-testes`, seleção dos testes do envio).

- ci: e6cb74b1edd0ec423af75ec11f47c7e7383ee720 verde
- O head e6cb74b1 só acrescenta `docs/reviews/v049-constituicao-mock.md` sobre o c5ada76e revisado (árvore do código igual); run 47961114151 com suíte 10/10, instalação, bateria e catraca verdes; `bateria (suíte verde, falta parecer)` espera este parecer.
- rodado aqui, um por vez com `FORGE_SUITE_PROCS=1`: `tests.test_constituicao_mock_contrato` (6, OK) e `tests.test_testes_tocados` (219, OK, 1 pulado).

## Leitura
- Mapa só acrescenta: `bin/forge-testes:270` e `bin/forge-testes:286` ficam antes das regras genéricas que cobriam os dois caminhos (`(migrations|templates)/.*` e `(agents|skills|docs)/.*`, primeira que casa). Sonda local comparando o MAPA da develop com o do head: para `templates/projeto/docs/constituicao.md` e `docs/regras/R-QA.md` o destino novo é superconjunto do antigo (só ganha `test_constituicao_mock_contrato`), nenhuma entrada removida nem regra anterior sombreada.
- `R-QA` intocada: o diff não toca `docs/regras/`; o item em `templates/projeto/docs/constituicao.md:13` cita `R-QA` e a skill pelo ID e acrescenta um portão (mais exigente), sem afrouxar o existente; o teste barra cópia de frase da regra.
- Neutralidade (`R-NEUTRO`): o item não traz nome de projeto, ferramenta nem stack ("API, evento ou esquema entre camadas"); o teste barra nomes de ferramenta de mock e E2E no item.
- Teste novo: só lê arquivos do repositório, sem rede, subprocesso nem escrita.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, comparação do MAPA, os dois testes tocados. Varredura de segredos, de dependências e de workflows não se aplicam (sem segredo, dependência nem workflow no diff).
