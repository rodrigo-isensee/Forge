---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-prazo-na-linha
commit: 9ec6abf279b3beec82f41ca523da2a216a34f43f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049, prazo estourado na linha do forge-mutante (PR 1477, E1.2114)

Primeira rodada, diff inteiro de `f7e2ddec` a `9ec6abf2` (`bin/forge-mutante`, `tests/test_forge_mutante.py`, a spec de mutantes e o fragmento do changelog). Classe C. Os commits depois do `commit:` só trazem o parecer de review (`docs/reviews/`), sem código.

- ci: 9ec6abf279b3beec82f41ca523da2a216a34f43f verde
O `gh pr checks 1477` lido no head do PR (503c15fd, o commit do parecer de review sobre o 9ec6abf2) está verde, fora `bateria (espera parecer)`, que espera o parecer (PARECER-LE-O-CI).

## Achados
- A1 (recomendado) bin/forge-mutante:1607 · o par que passa do prazo segue sem a frase do prazo (o `rodar` do par não passa `estouro`); é o mesmo achado A1 do review, vira o mesmo cartão. Sem teste que o proteja, mas fora do pedido (MUTANTE-PRAZO-SEM-MOTIVO cobre controle e mutante).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Mutante que passa do `--prazo` sai `sem veredito · <arq>:<linha> · prazo de N s estourado`, rc 2 | `Execucao.test_teste_que_estoura_o_prazo_sai_2_sem_veredito` (2.ª parte, controle verde e mutante lento) | estouro no mutante | passou; cai na base |
| Controle que passa do `--prazo` sai `sem veredito · <arq> · prazo de N s estourado` (sem `:linha`), rc 2 | o mesmo teste (1.ª parte) | estouro no controle | passou; cai na base |
| Executor do mutante que cai sem registro não ganha a frase | `Execucao.test_processo_que_cai_e_sem_veredito_nunca_morreu_e_os_outros_seguem` (mutante novo que mata o próprio processo) | sem registro vs. prazo | passou; guarda provada pela mutação (passa na base, por desenho) |
| Sinal não ganha a frase; log fecha | `Execucao.test_sinal_no_segundo_plano_sai_sem_veredito_com_motivo_e_fecha_o_log` (existente) | SIGTERM, SIGHUP, SIGINT | passou |
| `rodar` ganha `estouro=None` (chamadas antigas seguem devolvendo None) | coberto pelo teste do sinal e do processo caído | padrão do parâmetro | passou |
| Spec M1 a M5 morre | `bin/forge-mutante tests/mutantes/v049-mutante-prazo-na-linha.json` | 5 guardas do diff | 5 de 5 morreram |

## Cenários e resultado real

**Vermelho antes do verde** (`bin/forge-testes --vermelho f7e2ddec44baff95316f2d26486e904f9a2f8da1 --modulos test_forge_mutante`, saída 0):

```
vermelho: base=f7e2ddec44ba head=503c15fd0a20 módulos=test_forge_mutante (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v049-mutante-prazo-na-linha.md, docs/reviews/v049-mutante-prazo-na-linha.md
mantidos no HEAD: tests/mutantes/v049-mutante-prazo-na-linha.json, tests/test_forge_mutante.py
tests.test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes · H=ok · B=falha · prova (asserção)
tests.test_forge_mutante.Execucao.test_teste_que_estoura_o_prazo_sai_2_sem_veredito · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=229; prova (asserção)=2
```

**Mutação** (`bin/forge-mutante tests/mutantes/v049-mutante-prazo-na-linha.json`, saída 0, rev=503c15fd0a20, mesmo código do `commit:`). Os cinco mutantes cobrem as cinco linhas de guarda mudadas no diff:
```
M1 · morreu · bin/forge-mutante:343
M2 · morreu · bin/forge-mutante:1561
M3 · morreu · bin/forge-mutante:355
M4 · morreu · bin/forge-mutante:355
M5 · morreu · bin/forge-mutante:1582
```

**Bordas, rodadas à mão** sobre o harness `Execucao` (script de apoio fora do repositório, sem tocar a árvore):
- `--prazo 1`: controle estoura, `M1 · sem veredito · lib.py · prazo de 1 s estourado`, rc 2; mutante estoura, `M1 · sem veredito · lib.py:3 · prazo de 1 s estourado`, rc 2.
- Dois mutantes lentos com `--processos 2` e `--prazo 1`: as duas linhas saem com a frase, rc 2.
- `--prazo 0` e `--prazo 3601`: recusados na entrada ("vai de 1 a 3600 segundos"), rc 2.
- Executor sem registro (`os.kill` -9 no mutante): `sem veredito · lib.py:3`, sem a palavra "prazo".
- Sinal: o teste existente cobre os três sinais, rc 128+sinal, log fechado; nenhuma frase de prazo.
- Cópia descartável removida depois do estouro (`list(self.tmp.iterdir()) == []`, parte do teste do prazo).

**Suíte e conferências:**
- `python3 -m unittest tests.test_forge.AntiDuplicacao`: 2 testes, OK.
- Os três testes do mutante tocados (`prazo`, `processo que cai`, `sinal`): 3 testes, OK.
- A suíte inteira roda só no CI do PR: todos os checks `suíte`, `bateria` (fora `espera parecer`) e `catraca` verdes no head do PR.

Carga: nenhuma rodada de E2E nem de velocidade; janela de carga não se aplica.

## Parecer
Aprovado. O estouro do prazo ganha a frase no mutante e no controle, o sinal e o executor sem registro seguem sem ela, a saída é 2 e o prazo de 1 s se comporta. O teste do prazo cai na base, a guarda do executor sem registro passa na base por desenho e é provada pelo mutante que a corta. Sem bug aberto.
