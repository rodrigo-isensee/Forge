---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r10-lista-protegida
commit: e5ad31778ed80b71f54a5018440cc38b74450de4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-11
---
# QA: v049, G2 R10 (E1.1552, PR 1403, classe C)

Código testado: `e5ad3177`. Os commits acima dele (92b113eb e 885aa155) só mexem em `docs/security/` e `docs/reviews/`. Passada única (`R-QA`), numa cópia própria da branch.

- ci: e5ad31778ed80b71f54a5018440cc38b74450de4 verde
- CI do head (check-runs do e5ad3177): o CI (run 48815939267) com as 10 partes da suíte, `bateria (python 3.14)`, `instalação`, `teto de pulados`, `bateria (passos)`, `bateria (pareceres)` e `bateria (verificações longas)` em success. `catraca` e `catraca (conferência)` falharam na 1.ª tentativa e passaram na seguinte (run 48816084412). `bateria` e `catraca` esperam o parecer. A suíte inteira não foi rerrodada aqui.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Criar a lista fechada dá 1 violação | `test_catraca.ListaFechadaDosPareceresEProtegida.test_criar_a_lista_da_uma_violacao` | arquivo novo sob PROTEGIDOS | passou; cai na base |
| Mudar a lista dá 1 violação | `test_mudar_a_lista_da_uma_violacao` | conteúdo | passou; cai na base |
| Renomear a lista (git mv) dá 1 violação | `test_git_mv_da_lista_da_uma_violacao` | renomeio | passou; cai na base |
| Apagar a lista (git rm) dá 1 violação | `test_git_rm_da_lista_da_uma_violacao` | remoção | passou; cai na base |
| Constante do leitor presa a PROTEGIDOS | `test_constante_do_leitor_esta_presa_a_protegidos` | prefixo | passou; cai na base |
| Forma do caminho, conteúdo, leitores, corte sem rótulo (T5 a T9, T11) | `ListaFechadaAtaquesDaSeguranca` (6 testes; T8 já exige o `forge-fechar` lendo `$lista_fechada`) | pasta no caminho, link simbólico, só espaço, main sem rótulo | passaram; caem na base |
| A dispensa do dia a dia não tira a lista (T10) | `test_t10_a_dispensa_do_dia_a_dia_nao_tira_a_lista` | dispensa | passou; guarda de regressão, também passa na base |
| 3b lê LISTA_FECHADA do leitor único e sem ela para antes do merge | `test_fechar_agregado.FecharAgregado.test_d3_sem_lista_fechada_no_leitor_unico_para_antes_do_merge` | módulo sem a constante: rc 1, sem merge | passou; cai na base |
| 3b só roda com a lista na develop | `test_sem_a_lista_o_passo_nem_roda` | lista ausente | passou (regressão) |

## Vermelho antes do verde
Comando: `bin/forge-testes --vermelho 34899e71 --modulos test_catraca,test_fechar_agregado`, saída 0. Fecho da saída:
```
tests.test_fechar_agregado.FecharAgregado.test_d3_sem_lista_fechada_no_leitor_unico_para_antes_do_merge · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=529; prova (asserção)=11; prova (exceção)=1
```
Provam 12 testes: 11 dos 12 das duas classes novas de `test_catraca` (a exceção é o T9; o T10 é regressão) e o D3 do `test_fechar_agregado`. Conferido à parte, com o `tests/catraca.py` da base sob o `test_catraca.py` novo: `Ran 12 tests ... FAILED (failures=10, errors=1)`, só o T10 passa. Os 12 passam no head (CI).

## Mutantes (R10-M1, R10-M2, C3-M24)
O `bin/forge-mutante` recusou por carga (`load1/nproc 1.00 no teto 0.75`, nada executado), então rodei à mão, em cópias descartáveis: troca `de`→`para` das specs (cada `de` ocorre 1 vez), com controle sem a troca, nos testes declarados. `--cobertura --base 34899e71` lista as guardas `bin/forge-fechar:2474`, `2479` e `2481` como `coberta`.
```
R10-M1 mutante rc=1 FAILED (failures=1) · controle rc=0 OK
R10-M2 mutante rc=1 FAILED (failures=1) · controle rc=0 OK
C3-M24 mutante rc=1 FAILED (failures=1) · controle rc=0 OK
```
Os 3 morreram com o controle verde; nenhum sobrevivente.

## Bordas e limites
Janela de carga: `cpu.pressure` não existe neste cgroup; não é teste de velocidade nem E2E, sem efeito no veredito. Sem interface, acessibilidade não se aplica. O fechamento para outra base que não a develop não lê a lista (R10-M1 cobre).
