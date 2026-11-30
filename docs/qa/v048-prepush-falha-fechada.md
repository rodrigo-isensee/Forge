---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-prepush-falha-fechada
commit: d6794da161b4f127ab70e5539c6e26490e88433a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 PREPUSH-MODELO-FALHA-ABERTA (E14.643)

- ci: d6794da161b4f127ab70e5539c6e26490e88433a verde

Delta de 89c8f592 até d6794da1. Não havia parecer anterior de QA gravado na branch (`docs/qa/v048-prepush-falha-fechada.md` não existia), então não há achado anterior a revalidar; o parecer cobre todo o diff.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem `dirname`, o pre-push do modelo barra o envio em vez de soltá-lo (PREPUSH-MODELO-FALHA-ABERTA) | `ModeloFalhaFechada.test_sem_dirname_o_envio_roda_a_checagem_do_projeto_e_e_barrado` | utilitário ausente do PATH (`dirname` sai 127) | passou |
| Cada guarda tocada importa (voltar ao `dirname`; pasta vazia com barra no `$0`) | `ModeloFalhaFechada.test_mutantes_da_guarda` | `$0` com e sem barra | passou |
| O diff da proposta aplica limpo ao modelo | `modelo_corrigido` (`git apply` numa cópia) | n/a | passou |
| Mapa do `bin/forge-testes` roda o teste ao tocar o modelo e a proposta | duas linhas do MAPA | n/a | conferido no diff |

## Vermelho antes do verde
`bin/forge-testes --vermelho 89c8f592104c5bec01390307e2f13b941bee862f --modulos test_pre_push_trava`:

```
vermelho: base=89c8f592104c head=d6794da161b4 módulos=test_pre_push_trava (restrito por --modulos)
tests.test_pre_push_trava.ModeloFalhaFechada.test_mutantes_da_guarda · H=ok · B=erro · prova (API ausente)
tests.test_pre_push_trava.ModeloFalhaFechada.test_sem_dirname_o_envio_roda_a_checagem_do_projeto_e_e_barrado · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=49; prova (API ausente)=2; pulado=4
```

"API ausente" só mostra que a classe não existia na base. A prova do defeito é a reprodução direta: `ModeloFalhaFechada.envia()` com o modelo atual (linha `dirname`, sem patch) devolve rc=0 e saída vazia (falha aberta, o `pre-push.local` não roda); com o diff da proposta aplicado devolve rc=1 e `local-rodou`. O teste falha sem o patch e passa com ele.

## Mutação
Os dois mutantes do teste (voltar ao `dirname`; `hook_dir=""`) morrem (a falha aberta volta, a asserção cai). O gancho não muda neste PR, então não há linha de guarda de arquivo de controle mudada e o `forge-mutante` não se aplica.

## Execução
Local: `python3 -m unittest tests.test_pre_push_trava.ModeloFalhaFechada` = 2 testes OK. CI do head (`gh pr checks 1039`): todos verdes, partes 1 a 5 da suíte inclusas, fora `bateria (pareceres)`, `bateria` e `catraca`, que esperam os pareceres.

## Achados
- A1 (recomendado) tests/test_pre_push_trava.py:906 · o teste aplica o diff da proposta quando a linha antiga existe, então não falha se o dono nunca aplicar o patch; o defeito só some do modelo com o patch aplicado (limite do desenho, arquivo do dono).
