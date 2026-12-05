---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-2b-head-rotulo
commit: 5a49eab4bc066f3f2125ffb180f274ec862d2430
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049-fechar-2b-head-rotulo (E1.558, PR 1254, FECHAR-2B-HEAD-NOVO-E-ROTULO-EM-LACO)

- ci: 5a49eab4bc066f3f2125ffb180f274ec862d2430 verde

`gh pr checks 1254` no head: os 22 checks em `pass` (a `suíte parte 8/10` estava pendente na 1.ª leitura e passou na 2.ª), os demais `skipping` (só da develop). Nenhum mutante rodou aqui (a mutação é do CI); a suíte completa é do CI.

## Critério -> teste -> resultado
Sem especificação de UX; as obrigações são as duas partes da regra FECHAR-2B-HEAD-NOVO-E-ROTULO-EM-LACO, lidas no cabeçalho do módulo de teste e no `changelog.d`.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| (a) merge que muda o patch para sem enviar | `HeadNovoNo2b.test_merge_que_muda_o_patch_para_sem_enviar` | merge limpo com contexto mudado (linhas 3 e 5) | passa; cai na base |
| (a) renomeio pela base muda o patch | `test_fechar_base_andou.test_h4_renomeio_pela_base_muda_o_patch_e_para_sem_enviar` | edição levada a outro caminho | passa; cai na base |
| (a) merge sem mudança de patch traz e grava a linha "pareceres de X valem para Y" | `test_mesmo_arquivo_longe_do_patch_...`, `test_outro_arquivo_traz_...` | mesmo arquivo longe do patch (linhas 2 e 18); arquivo outro | passam; caem na base |
| (a) leitura que falha (merge-base, diff-tree antes, diff-tree depois) para sem enviar | `HeadNovoNo2b.test_leitura_que_falha_para_sem_enviar` (3 subcasos) | falha de cada leitura, isolada | passa; cai na base |
| (b) com rótulo, sem arquivo em comum: o dono junta pelo GitHub, sem pedir envio | `RotuloNo2b.test_sem_arquivo_em_comum_...` | real e `--dry-run` | passa; cai na base |
| (b) com rótulo e arquivo em comum: lista e pede trazer a base | `RotuloNo2b.test_com_arquivo_em_comum_lista_...` | real e `--dry-run`; arquivo comum `c` e não comum `outro.md` | passa; cai na base |
| (b) comparação de arquivos que falha para | `RotuloNo2b.test_comparacao_dos_arquivos_que_falha_para` (2 subcasos) | primeira e segunda leitura do diff-tree; não cai em "junta pelo GitHub" | passa; cai na base |
| parada com rótulo já existente (ajustada) | `test_fechar_rotulo_perdido.test_rotulo_no_pr_aberto_para_o_2b_sem_enviar_o_merge` | texto novo sem arquivo em comum | passa; cai na base |

## Vermelho antes do verde
`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho d2dd4dd2aa753376e541534133faf54992af75fc --modulos test_fechar_2b_head_rotulo,test_fechar_base_andou,test_fechar_rotulo_perdido`, saída 0:

```
vermelho: base=d2dd4dd2aa75 head=5a49eab4bc06 módulos=test_fechar_2b_head_rotulo,test_fechar_base_andou,test_fechar_rotulo_perdido (restrito por --modulos)
contagem: não prova (passa na base)=56; prova (asserção)=9
```
Os 9 que provam (H=ok, B=falha): os 7 de `test_fechar_2b_head_rotulo` (todos), `test_h4_renomeio_pela_base_muda_o_patch_e_para_sem_enviar` e `test_rotulo_no_pr_aberto_para_o_2b_sem_enviar_o_merge`. Os 56 restantes são testes herdados que seguem verdes no head (nenhum cai no HEAD); os `comum_longe` trocados em `test_fechar_base_andou` passam também na base, de propósito (caminho legítimo que o conserto não pode apertar).

## Bordas conferidas
- Campo ausente / leitura que falha: as três leituras do patch e as duas dos arquivos têm teste de falha fechada; nenhuma envia, abre PR nem mescla (`nada_enviado`).
- Limite: linhas 2 e 18 de um arquivo de 20 (contexto de 3 linhas não se toca) traz; linhas 3 e 5 (contexto toca) para.
- Entrada inválida: rótulo ausente segue pelo caminho anterior (`test_sem_o_rotulo_o_2b_traz_a_base_como_antes`, herdado, verde).
- Cobertura das linhas mudadas: `bin/forge-mutante --cobertura --base d2dd4dd2` imprime só `não coberto: bin/forge-fechar` (a checagem lê condição Python; o arquivo é bash, fora do alcance dela). Na leitura do diff, cada guarda nova (`|| die` x3, `[ antes = depois ]`, `|| return 1` x3, o `if [ -z comuns ]`, os dois chamadores) tem um dos 12 mutantes FHR-H1..H12 declarados e um teste que a exercita; nenhuma linha de guarda sem mutante. A rodada dos mutantes é do CI.

## Observações (sem achado)
- `arquivos_em_comum` termina em `comm` dentro de um pipeline: falha dele não seria vista, mas as duas leituras de diff-tree antes dele são conferidas e falham fechado.
- O patch-id é conservador (contexto conta): merge limpo que toca o contexto de uma linha da branch para, mesmo sem mudança semântica; o texto da parada diz o caminho (trazer a base e pedir revalidação pelo delta).
