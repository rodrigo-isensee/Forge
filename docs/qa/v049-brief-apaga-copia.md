---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-apaga-copia
commit: 3ea019f0487838b565341b90bcb4f0b4a1927e2f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v049, o brief diz que a cópia sai só pelo `forge-copia limpar` (PR 1892, E1.4206)

**Aprovado, sem achados.** A frase sai uma vez nas quatro formas da linha da cópia, e a conferência da linha no selo acompanha. O `brief selar` pela linha de comando não foi executado (ver "Não verificado").

- ci: 3ea019f0487838b565341b90bcb4f0b4a1927e2f verde

afrouxamento real: não. Nenhuma recusa, teto ou regra muda no código. A única conferência que depende do texto da linha (`molde_da_copia_do_parecer`) passa a exigir também a frase nova. O rótulo é pedido porque `bin/forge-check` é arquivo protegido.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.4193: o brief diz que a cópia sai pelo `forge-copia limpar`, nunca por `rm` | CT-01 | quatro formas, uma vez cada | passou |
| E1.4193: `rm` não aparece em outro ponto do brief | CT-01 | brief inteiro | passou |
| E1.4206: a linha nova passa na conferência da cópia que o selo usa | CT-02 | parecer com código à parte | passou pela função; selo pela linha de comando não executado |
| E1.4206: brief gerado antes e conferido depois diz o próximo passo | CT-03 | review, segurança e QA | passou |

## Cenários e resultado real
Briefs gerados num pedido de teste `t1`, em repositórios descartáveis, com o `forge-check brief gerar` da cópia do PR. Cada linha conta a frase na linha da cópia e o `rm` no resto do brief.

**CT-01**

| Forma | Etapas | Frase | `rm` fora dela | Caracteres |
|---|---|---|---|---|
| cópia nova do código | codigo | 1 | 0 | 3378 |
| cópia nova do parecer | review, seguranca, qa | 1 em cada | 0 | 3615 a 4271 |
| cópia já criada | codigo | 1 | 0 | 3139 |
| código à parte | codigo, review, seguranca, qa | 1 em cada | 0 | 3426 a 4381 |

**CT-02.** `copia_fora_do_sha` da cópia do PR, nos briefs de parecer com código à parte gerados por ela: sem reprovação nos três. Além disso, `forge-check brief <arquivo>` (só leitura) nos nove briefs reprovou pelo que um brief sem preencher reprova, e nenhuma linha se refere à frase. No de código à parte da etapa codigo saiu também `citação: sha ... não existe`, que o forge-check da base dá igual no brief dele.

**CT-03.** Briefs de parecer com código à parte gerados pelo `forge-check` da base (28756934) e conferidos pelo do PR, nos três:

`base: a cópia do parecer no corpo (`worktree add` ou o sufixo `-parecer-`) diverge do Revisar-sha a702702e851c; gere o brief de novo`

- O próximo passo está na mensagem: gerar o brief de novo.
- O trecho "diverge do Revisar-sha" é o texto que já existia; aqui o sha é o mesmo e o que difere é a frase.
- O `brief <arquivo>` do mesmo brief antigo soma `citação: sha a702702 não existe ...`, porque a linha antiga deixa de ser a canônica. Regerar o brief resolve as duas.
- Pela leitura de `hooks/agentes.py`, brief já selado nessa forma só ganha aviso de brief vencido no disparo, sem recusa.

**A ferramenta que a frase indica.** `forge-copia limpar --seco` na worktree criada pelo comando do brief de código à parte (parecer): a cópia é aceita como destino e fica, com `o item ... não acabou: sem PR fechado e sem vazio: sim`, com um `gh` falso sem PR. A frase não manda apagar na hora, e a recusa mantém o trabalho.

## Testes e vermelho
- Classe nova, no head: `python3 -m unittest tests.test_brief_copia_instala.BriefDizComoACopiaSai` rodou 4 testes, OK.
- Vermelho: a mesma classe sobre a árvore da base (`git archive` de 28756934, mais o arquivo de teste do head) rodou 4 testes, `FAILED (failures=7)`, todos `0 != 1` na contagem da frase (contando subtestes).
- O `forge-testes --vermelho` não foi usado: ele roda o módulo inteiro, e o brief limitou à classe nova.

## Mutação (job do CI no head revisado, check-run 161812722436)
```
base=28756934c2ee1297a40d05eae43ea6ee6d75dcc9 mb=28756934c2ee1297a40d05eae43ea6ee6d75dcc9 rev=84b3266023ef07b67c13ad06abc4e8e13d3cba1f
M1 · morreu · bin/forge-check:12493
M2 · morreu · bin/forge-check:12502
M3 · morreu · bin/forge-check:12609
M4 · morreu · bin/forge-check:12612
M5 · morreu · bin/forge-check:12616
```
A lista cobre as linhas mudadas em `bin/forge-check`: a constante e as quatro formas.

## Acessibilidade
Não se aplica: o diff não tem tela.

## Carga da rodada (`cpu.stat`)
Início: `usage_usec 27541015378`, `nr_throttled 68397` de 71050, `throttled_usec 56494510730`. Fim: `usage_usec 29067272362`, `nr_throttled 72213` de 74866, `throttled_usec 59885499685`.

## Não verificado
- `forge-check brief selar`: o hook `R-CONFORMIDADE` barrou, para o papel qa, a chamada que trazia `forge-check brief selar --help` (o pedido e o Histórico são do jarvis). Não foi repetida de outra forma. O que o selo lê da linha da cópia foi conferido por CT-02 e CT-03; a suíte do CI está verde.
- O efeito no disco: a frase orienta, não impede o `rm`.
- O achado A1 do review (tamanho do brief perto do teto) não foi refeito.
