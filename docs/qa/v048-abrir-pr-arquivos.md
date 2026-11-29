---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-arquivos
commit: f478aec3916cb2b5f40a3c6cffbb4e4223398475
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-abrir-pr-arquivos (E14.316, 1ª rodada)

- ci: f478aec3916cb2b5f40a3c6cffbb4e4223398475 verde

CI do head f478aec3 (run 46252118045): suíte 1 a 5 de 5, teto de pulados, instalação, bateria (passos, pareceres, verificações longas, python 3.14) e catraca, todos success. O run do commit de parecer de segurança (01c44d27) é posterior e só toca docs/security.

## Achados

## Critério → teste → resultado
Obrigação: O2 PR3 (E14.316), `forge-abrir-pr --brief` lista os arquivos do diff fora da linha `arquivos:` e sai 1 sem gh.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| tudo declarado ou aceito cria o rascunho | ArquivosDoBrief.test_tudo_declarado_ou_aceito_cria_o_rascunho | aceitos: teste, spec do pedido, fragmento, pareceres, derivados | passou; vermelho na base |
| arquivo fora sai 1 com a lista, sem gh | ArquivosDoBrief.test_arquivo_fora_da_linha_sai_1_com_a_lista_sem_gh | logo fora do limite: tests/test_dir/b.py, spec de outro pedido, docs/reviewsx, derivado com sufixo | passou; vermelho na base |
| brief ilegível sai 2 sem gh | ArquivosDoBrief.test_brief_ilegivel_sai_2_sem_gh | arquivo ausente | passou; vermelho na base |
| sem --brief não confere | ArquivosDoBrief.test_sem_brief_o_diff_nao_e_conferido | opção ausente (regressão; passa na base por desenho) | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho origin/develop --modulos test_forge_abrir_pr` (rc=1 pelos testes herdados que passam na base e por desenho não provam; os 3 novos provam; nenhum cai no HEAD):

```
vermelho: base=1bc336800b4f head=f478aec3916c módulos=test_forge_abrir_pr (restrito por --modulos)
ArquivosDoBrief.test_arquivo_fora_da_linha_sai_1_com_a_lista_sem_gh · H=ok · B=falha · prova (asserção)
ArquivosDoBrief.test_brief_ilegivel_sai_2_sem_gh · H=ok · B=falha · prova (asserção)
ArquivosDoBrief.test_tudo_declarado_ou_aceito_cria_o_rascunho · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=18; prova (asserção)=3
```

## Mutantes
`bin/forge-mutante --cobertura --base 1bc336800b4f`: as três condições mudadas (linhas 82, 135, 156) têm mutante (M1 a M8). `bin/forge-mutante tests/mutantes/v048-abrir-pr-arquivos.json`:

```
M1 · morreu · bin/forge-abrir-pr:156
M2 · morreu · bin/forge-abrir-pr:135
M3 · morreu · bin/forge-abrir-pr:82
M4 · morreu · bin/forge-abrir-pr:82
M5 · morreu · bin/forge-abrir-pr:80
M6 · morreu · bin/forge-abrir-pr:80
M7 · morreu · bin/forge-abrir-pr:82
M8 · morreu · bin/forge-abrir-pr:82
```
8 de 8 mortos, nenhum sobrevivente.

## Cenários e resultado real
Todos os testes de `test_forge_abrir_pr` passam no head. O diff (bin/forge-abrir-pr, teste, spec de mutantes, fragmento, índice derivado) está no escopo. Sem bug aberto.
