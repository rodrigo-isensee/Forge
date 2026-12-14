---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-promover-contrato-zero
commit: c5f0ad2e84283ff78356bee78de2666a02d5c739
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (E1.2127, PR 1481, código do E1.1685/E1.2119)

- ci: c5f0ad2e84283ff78356bee78de2666a02d5c739 verde
Todos os checks do c5f0ad2e concluídos e verdes, fora `bateria (pareceres)`, `bateria` e `catraca` (a catraca e a conferência dela aguardam parecer); o head do PR (fbe35f61) só soma os pareceres de review e segurança em docs/.

## Escopo testado
Diff do código contra a base 26cb48a8: `scripts/promover-homolog.py:133` (um `elif` novo em `conferir_pareceres`), 4 testes novos em `tests/test_promover_homolog.py`, spec de mutantes `tests/mutantes/v049-promover-contrato-zero.json` e fragmento de changelog. Sem leitura de UX/API (não há); obrigações do pedido E1.1685 numeradas abaixo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 `.md` com `contrato: 0` e sem o campo `parecer` fica fora da conta e não para a promoção | `Pareceres.test_contrato_zero_sem_parecer_e_documento_livre` | ausência do campo `parecer` | passou (cai na base: prova) |
| CA-2 `contrato: 0` com `parecer` reprovado ou vazio segue parando | `Pareceres.test_contrato_zero_com_parecer_nao_aprovado_segue_parando` (2 subtestes) | valor vazio e valor reprovado | passou |
| CA-3 só o `0` exato dentro do frontmatter vale (`00`, `0 x`, `Contrato: 0`, `contrato: 0` só no corpo) | `Pareceres.test_contrato_zero_fora_do_frontmatter_ou_inexato_segue_parando` (4 subtestes) | logo fora do limite do valor; corpo x frontmatter | passou |
| CA-4 o que não é `.md` ou começa com `_` segue ignorado, com ou sem contrato 0 | `Pareceres.test_contrato_zero_fora_dos_pareceres_fica_como_hoje` | nome com `_`, extensão | passou |
| CA-5 contrato 1 reprovado e parecer sem frontmatter seguem parando (regressão) | `Pareceres.test_parecer_sem_frontmatter_ou_sem_valor_para`, `test_sem_frontmatter_fora_da_regra_livre_segue_parando`, `test_parecer_aprovado_passa` (já existentes) | frontmatter ausente; aprovado | passou |

## Vermelho antes do verde
Comando: `bin/forge-testes --vermelho 26cb48a8fb61d952dabeebc61ea812650a9e354a --modulos tests.test_promover_homolog` (abaixo, só as linhas dos testes novos e o cabeçalho; as outras 71 passam nos dois lados)
```
vermelho: base=26cb48a8fb61 head=fbe35f61223a módulos=test_promover_homolog (restrito por --modulos)
tests.test_promover_homolog.Pareceres.test_contrato_zero_sem_parecer_e_documento_livre · H=ok · B=falha · prova (asserção)
tests.test_promover_homolog.Pareceres.test_contrato_zero_com_parecer_nao_aprovado_segue_parando · H=ok · B=ok · não prova (passa na base)
tests.test_promover_homolog.Pareceres.test_contrato_zero_fora_do_frontmatter_ou_inexato_segue_parando · H=ok · B=ok · não prova (passa na base)
tests.test_promover_homolog.Pareceres.test_contrato_zero_fora_dos_pareceres_fica_como_hoje · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=71; prova (asserção)=1
```
Leitura: o teste do comportamento novo (CA-1) cai na base e passa no head. Os outros três guardam o que não pode afrouxar e por isso passam na base; quem prova que eles guardam é a mutação abaixo. Nenhum teste cai no head.

## Mutantes (pedido de controle)
Cobertura: `bin/forge-mutante --cobertura --base 26cb48a8fb61d952dabeebc61ea812650a9e354a` lista a única condição mudada (`scripts/promover-homolog.py:133`) como coberta pelos três mutantes declarados; nenhuma guarda sem mutante.
Rodada: `bin/forge-mutante tests/mutantes/v049-promover-contrato-zero.json`, saída 0:
```
forge-mutante: pedido=v049 rev=fbe35f61223a spec=213406d5edf71db8a9cf97a853f0404a415deeb3ea98b655363c9ea1166abf81
morreu · scripts/promover-homolog.py:133   (contrato 0 deixa de olhar o campo parecer)
morreu · scripts/promover-homolog.py:133   (0 exato vira prefixo 0)
morreu · scripts/promover-homolog.py:133   (o ramo novo desligado)
```
O semáforo da máquina recusou por falta de pasta no sandbox; o próprio `forge-mutante` conferiu a folga (load 0.00, 13,2 GB livres) e seguiu, sem contornar. Sem sobrevivente.

## Janela de carga (cgroup, cpu.stat; sem PSI)
Início: usage_usec 31211561902, throttled_usec 9167309885. Fim: usage_usec 31905307427, throttled_usec 9192959272 (cerca de 25 s de throttling em 694 s de CPU, ~3,6%): rodada sem carga relevante.

## Observações
- A1 do review (recomendado, chave indentada ` contrato: 0` que o `frontmatter()` do promover aceita e o `forge-check` não) lido do review, não reproduzido por mim; mais frouxo só nesse caso, e o `forge-check docs` do CI barra antes. Concordo com a classificação: cartão depois do merge, sem bloqueio de QA.
- Sem bug aberto; sem arquivo em docs/qa/bugs/.
