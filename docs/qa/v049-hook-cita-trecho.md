---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-hook-cita-trecho
commit: 37bf048ae2b84ffeeea15d1e4dc226e3d0f928d5
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 hook-cita-trecho (PR 1256, E1.640)

- ci: 37bf048ae2b84ffeeea15d1e4dc226e3d0f928d5 verde

CI do PR 1256 no head: `gh pr checks 1256` com tudo `pass` (partes 1 a 10 da suíte, teto de pulados, instalação, verificações longas, pareceres, passos, python 3.14), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes por desenho. O rótulo `afrouxa-regra` dos hooks é do dono e ainda não está no PR: o pendente da catraca não reprova este parecer (decisão do dono, `R-DECISAO`).

## Critério → teste → resultado
Obrigação: HOOK-CONFORMIDADE-CITA-TRECHO e HOOK-MSG-SEGMENTO (C-A6-1 a C-A6-3, A1 da segurança), PERFIL-FIFO.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Toda recusa do conformidade cita o trecho (fixtures do item e dos caminhos fora do `barrar`) | `test_hook_conformidade_trecho.PeloHook.test_fixtures_do_item` | recusa longa, escrita pelo fim, erro interno, valor com espaço | passou |
| Cauda com o trecho; sem trecho, sem cauda | `Citacao.test_cauda_com_o_trecho`, `test_sem_trecho_sem_cauda` | vazio, só invisível | passou |
| Corte em 50 caracteres | `Citacao.test_corta_em_50_com_reticencias_e_nao_antes`, `PalavrasDaEntrada.test_caminho_de_exatamente_50_inteiro` | 50 inteiro, 51 corta | passou |
| Máscara de NOME=valor e token do GitHub, só eles | `Citacao.test_mascara_atribuicao_e_token_e_so_eles`, `PalavrasDaEntrada.test_comando_em_palavras_com_a_atribuicao_entre_aspas_inteira` | valor com espaço entre aspas | passou |
| Crase vira aspa, controle e bidi saem (C-A6-1/2) | `Citacao.test_crase_vira_aspa_e_invisiveis_saem` | invisível | passou |
| Entrada sem forma não cita nem quebra; comando vence caminho; caminho pelo fim | `PalavrasDaEntrada.test_entrada_sem_forma_nao_cita_nem_quebra`, `test_comando_vence_o_caminho_e_o_vazio_nao`, `test_caminho_curto_inteiro_e_longo_pelo_fim` | None, tipos errados, comando vazio | passou |
| O trecho nunca corta o motivo nem o Corrigir (C-A6-3) | `test_hooks.Hooks.test_trecho_so_entra_se_a_linha_inteira_cabe`, `test_trecho_nunca_corta_o_motivo_nem_o_corrigir` | 200 caracteres | passou |
| Perfil iniciante segue com o texto simples | `test_hooks.RecusaComFifoNoPerfil.test_perfil_iniciante_recebe_o_texto_simples` | perfil iniciante | passou |

## Cenários e resultado real
Testes afetados rodados um por vez, na cópia do head (`FORGE_SUITE_PROCS=1`), todos `OK` (1 teste cada): os 3 de `test_hooks` acima e `PeloHook.test_fixtures_do_item`. Sem suíte completa nem mutação local (mutantes no CI).

Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_hook_conformidade_trecho`):
```
vermelho: base=d7841adcf39c head=37bf048ae2b8 módulos=test_hook_conformidade_trecho (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-hook-cita-trecho.md, hooks/_comum.py, hooks/conformidade.py, tests/apoio_volta_unica.py, tests/provas/v0479-corpus-custo.md
contagem: prova (API ausente)=10; prova (asserção)=1
```
O teste da citação cai na base: 10 por API ausente (citacao, palavras_da_entrada) e `test_fixtures_do_item` por asserção; nenhum cai no head.

## Mutantes e specs alinhadas (leitura, sem rodar)
- `bin/forge-mutante --cobertura --base origin/develop`: rc=0, nenhuma condição mudada sem mutante. Toda linha de guarda nova ou mudada em `hooks/_comum.py` (2601 a 2630: isinstance do dict, comando, caminho, 50, `not trecho`, INVISIVEIS, crase, `igual and fullmatch`, TOKEN_DO_GITHUB) e em `hooks/conformidade.py` (`self.trecho or palavras_da_entrada`, `texto or f"..."`) consta como `coberta` por M1 a M10 de `v049-hook-cita-trecho(-2).json`, M10 a M24 de `hook-conformidade-034-5.json` e M7 de `v0481-perfil-fifo.json`. A saída marca `declarado, não provado`: a prova é a rodada de mutantes do CI.
- As 3 specs alinhadas (`hook-conformidade-034-5`, `v0481-g4-f1-aviso-2`, `v0481-perfil-fifo`) apontam o arquivo certo e usam a mesma condição do código novo. Conferi à mão que todo `de` de `hooks/_comum.py` e `hooks/conformidade.py` ocorre uma vez no head (os duplicados achados são de `s8-verde-protegido` e `v0451-n1n3`, que o diff não toca).
- Isenta: `conformidade.py` `<= LIMITE_MENSAGEM` (condição removida; o corte vive em `_comum.mensagem`, coberto pelo M13 da 034-5). Aceita.
- Os testes declarados em M13, M15 e M17 da 034-5 passaram de `test_fixtures_da_trilha_034` para `test_trecho_so_entra_se_a_linha_inteira_cabe`: coerente, o teste exercita `citacao` direto.

Mutante sobrevivente: nenhum conhecido; a rodada fica com o CI (sobrevivente bloqueia).

## Bugs
Nenhum aberto.
