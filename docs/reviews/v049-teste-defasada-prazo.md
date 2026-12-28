---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-defasada-prazo
commit: 5258c358aa5f35c6f9d8cab372415af958cea59d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049 E1.4312 (PR 1908)

## Parecer
Aprovado, sem achados. Escopo lido: o diff do commit contra a base 6430cd181, em `tests/test_forge.py` e no fragmento de `changelog.d/`.

- ci: 5258c358aa5f35c6f9d8cab372415af958cea59d verde

**Folga ou lentidão escondida:** folga. O prazo está no apoio `check` da classe, cujos testes conferem código de saída e texto, nunca duração. O que se perde é só um alarme acidental: um comando que levasse entre 60 s e 300 s caía e agora passa. Ele nunca foi declarado como medida de desempenho, e o autor mediu 1,31 s no pior caso com carga (medida dele, não refeita).

**Regra de custo:** nenhuma encontrada que dependa dos 60 s, na busca em `docs/regras/`, `praticas.md`, `docs/economia-de-tokens.md` e na skill `qa-testing`. O custo real é de tempo de CI: um travamento isolado soma até 5 min à parte da suíte. A parte mais longa deste run levou 8 min 40 s, e o teto do job é de 20 min. Com vários travamentos na mesma parte, o job pode cair pelo teto, ainda vermelho, mas sem o nome do teste no resumo. O critério de reversão do PR cobre o caso.

**O teste novo prova o travamento:** sim. Ele troca o comando por um que dorme 30 s, baixa o prazo da instância para 1 s e exige `TimeoutExpired` pelo mesmo `check` que os outros testes usam. A subclasse `HookParecerGuardaDaVersaoNoProjeto` herda o teste e o prazo.

**Mutantes:** o PR não declara spec em `tests/mutantes/`; o diff só toca teste e não muda guarda de produção. Rodei quatro à mão, numa cópia temporária, e o teste novo caiu em todos:

| Mudança em `tests/test_forge.py` | Resultado do teste novo |
|---|---|
| linha 4709 sem o `timeout` | falha: `TimeoutExpired not raised` |
| linha 4709 com o literal 60 no lugar da constante | falha: `TimeoutExpired not raised` |
| linha 4690 com a constante em `None` | erro: `TypeError` na comparação com 300 |
| linha 4690 com a constante em 600 | falha: `600 not less than or equal to 300` |

**Testes rodados à mão:** `FerramentaDefasadaNoProjeto` e `HookParecerGuardaDaVersaoNoProjeto`, 25 testes, OK em 52,7 s, com carga média perto de 21. O resto de `tests/test_forge.py` e a suíte vêm do CI. A queda de 04/12 não foi reproduzida, nem pelo autor nem aqui.

afrouxamento real: não. Nenhuma regra, trava ou asserção sai; o prazo do subprocesso de teste cresce, e o comando travado continua a derrubar o teste, agora com prova própria e teto de 300 s.
