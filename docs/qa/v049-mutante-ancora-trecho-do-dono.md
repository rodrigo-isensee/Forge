---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-ancora-trecho-do-dono
commit: 4d56eeafe43b246caf7b1d2ec4bdc61651e65e79
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 (mutante-ancora-trecho-do-dono)

QA do PR 1356 (E1.1136, cobre E1.1133, `MUTANTE-SPEC-ANTIGA-ANCORA-FORA-DA-FONTE`) no head `5cba56a2`. Cópia própria (`forge-copia`), só os testes do delta, um por vez, `FORGE_SUITE_PROCS=1`; a suíte inteira fica no CI.

- ci: 4d56eeafe43b246caf7b1d2ec4bdc61651e65e79 verde

`gh pr checks 1356` no head: todos os checks concluídos verdes (suíte 1 a 10 de 10, instalação, catraca (conferência), pareceres, passos, verificações longas, teto de pulados, árvore já provada); só `bateria (espera parecer)` pendente, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Trecho tira a âncora de spec fora do diff: rc 1 nos 3 modos (`--base`, `--base --rev`, `--todas`) | `ConferirTrechoDoDono.test_trecho_que_apaga_a_ancora_de_spec_fora_do_diff_sai_1_nos_tres_modos` | 0 ocorrências da âncora | passou; vermelho na base |
| Trecho que leva a spec junto sai 0; spec nova do trecho é conferida | `..._leva_a_spec_junto_sai_0_e_a_spec_nova_do_trecho_e_conferida` | spec criada ou editada pelo trecho | passou; vermelho na base |
| Spec de arquivo que o trecho não toca fica fora do `--base` | `..._spec_de_arquivo_que_o_trecho_nao_toca_fica_fora_do_base` | spec envelhecida alheia ao trecho | passou; vermelho na base |
| Isenta de spec fora do diff não entra; a do diff segue conferida | `..._isenta_de_spec_fora_do_diff_fica_fora_e_a_do_diff_segue_conferida` | `linha_base` de outra base | passou; vermelho na base |
| Com `--rev` lê do commit, sem `--rev` da árvore | `..._com_rev_as_specs_do_trecho_vem_do_commit_e_sem_rev_da_arvore` | commit × árvore | passou; vermelho na base |
| Trecho que apaga uma spec a tira da conferência | `..._trecho_que_apaga_uma_spec_tira_ela_da_conferencia` | spec ausente | passou; vermelho na base |
| Arquivo apagado ou trocado por link conta como ausente | `..._apaga_o_arquivo_ou_poe_link_no_lugar_tira_a_ancora` | link simbólico, apagado | passou; vermelho na base |
| Trecho que não aplica, ilegível ou vazio: rc 2, nada conferido | `..._nao_aplica_ilegivel_ou_vazio_sai_2_sem_conferir` | vazio, inexistente, contexto velho | passou; vermelho na base |
| `--trecho` só com `--conferir` | `..._trecho_vem_so_com_conferir` | 5 combinações recusadas | passou; vermelho na base |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho 7f062093aec7f5e68e1ce2390f56a3f8cad3288c --modulos test_forge_mutante`, rc 0: `vermelho: base=7f062093aec7 head=5cba56a2a74c módulos=test_forge_mutante (restrito por --modulos)`; `contagem: não prova (passa na base)=202; prova (asserção)=19`, nenhum caiu no head. Os 9 testes da classe estão entre os 19 (os outros 10, de classes existentes, também caem na base; a causa não foi investigada, não afeta o veredito e nenhum cai no head).
- Os 9 testes da classe, um por vez, no head: 9 de 9 `OK`.
- Mutantes: `bin/forge-mutante` nas duas specs do pedido (dez mutantes), rc 0, todos `morreu`: bin/forge-mutante:1666, :959, :960, :1014, :1037, :1107, :1111, :1122, :1034, :1109. A carga recusou uma rodada (load acima do teto); esperei e repeti, sem contornar.
- A guarda alterada da conferência de `--todas` (linha :1122) morre também pela spec antiga realinhada (`tests/mutantes/v047-specs-conferidas.json`, T4): `bin/forge-mutante tests/mutantes/v047-specs-conferidas.json --ids T4` → `morreu · bin/forge-mutante:1122`.
- `bin/forge-mutante --cobertura --base 7f062093…`: toda condição mudada aparece `coberta`; só `spec editada · tests/mutantes/v047-specs-conferidas.json` (a T4 realinhada), sem condição descoberta.
- Caso real do PR 1219, reproduzido à mão: patch (formato `git diff`) que troca a âncora de `hooks/recibo.py` (`return registro.get("type") == "assistant" and bool(`). `--conferir --todas --rev HEAD` sem o trecho: rc 1 por pendências antigas e sem a linha; com o trecho, a diferença é só `v048-recibo-contador-hook-4.json: a âncora da guarda de fala final · o trecho aparece 0 vezes em hooks/recibo.py` (e uma spec v049 que ancora no mesmo trecho). A âncora é acusada.
- Entradas ruins, `--conferir --todas --trecho`: patch vazio rc 2 (`No valid patches in input`); arquivo inexistente rc 2; lixo binário rc 2; caminho `../evil.txt` rc 2 (`invalid path`), nada escrito fora; patch que cria link simbólico e escreve através dele rc 2 (`beyond a symbolic link`). rc 2 nunca vira aprovação: sai antes de conferir e sem stdout.
- A pasta temporária tem `git init` próprio e some no fim (`TemporaryDirectory`); `git status` da árvore da cópia limpo depois de todas as rodadas (a árvore de trabalho não muda).
- Afrouxamento de regra: nenhum; o diff só acrescenta `--trecho` ao `--conferir`. A única troca em guarda existente é a condição de `isentas` (`todas or spec in do_trecho and spec not in nomes_do_modo`), coberta pelos testes e pela T4.
- Acessibilidade e E2E de stack: não se aplicam (ferramenta de linha de comando do Forge).

## Provas
- `forge-testes --vermelho`: rc 0 (acima). `forge-mutante` das duas specs: rc 0. T4: `morreu`.

## Volta 1: revalidação do delta 5cba56a2..4d56eeaf (head 4d56eeaf)
O parecer acima (feito no 5cba56a2) ficou desatualizado porque `bin/forge-mutante` mudou (conserto 5474d8f2 e mutantes 4d56eeaf). Cópia própria (`forge-copia`), só o delta, um teste por vez, `FORGE_SUITE_PROCS=1`. O CI do head `4d56eeaf` (CI, Catraca, Obsoletas) concluiu `success`; `gh pr checks 1356` no head atual: tudo verde, só `bateria (espera parecer)` pendente.

- A1 fechou: `caminho_na_copia` recusa com rc 2, antes de qualquer mkdir ou gravação, caminho com controle, absoluto, parte `..`, `.` ou vazia e destino cujo `resolve()` sai da cópia; `aplicar_trecho` a chama antes do `mkdir` e do `write_bytes`. Os ataques de caminho absoluto e de `..` saem 2 sem criar nada fora.
- A2 fechou: `nomes_do_numstat` toma o terceiro campo inteiro do `--numstat -z`; nome com TAB não se parte e cai na recusa de controle (a mensagem cita o nome inteiro). Renomeação sai rc 2 (o `-z` só dá o nome novo): falha fechada, sem escrita.
- Outro caminho de escrita fora da cópia: o único `mkdir`/`write_bytes` do trecho é o de `aplicar_trecho`, agora guardado; a leitura final segue por `alvo_seguro`. Não achei outro. Afrouxamento de regra: nenhum, o delta só acrescenta recusas.
- Os 12 testes de `ConferirTrechoDoDono` e os 10 de `ConferirTodas`, um por vez: 22 de 22 `OK`.
- Vermelho do delta: `bin/forge-testes --vermelho 5cba56a2a74cfab74dae4848fdcb410e0a96f378 --modulos test_forge_mutante`, rc 0: `contagem: não prova (passa na base)=220; prova (asserção)=4`, nenhum caiu no head. Os 4 que provam, falhos na base `5cba56a2` e passando no head: `ConferirTrechoDoDono` com caminho absoluto, com `..` e com nome com TAB, e `ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes`. Numa repetição, com a máquina carregada (load 7), 24 testes de `Execucao` caíram no head (rc 1, transitório): a classe inteira, 47 testes, passa `OK` no head rodada sozinha e a 1.ª rodada não teve regressão. O veredito vale pela rodada limpa; a repetição fica aqui à vista.
- Mutantes das duas specs do pedido (14), `bin/forge-mutante tests/mutantes/v049-mutante-ancora-trecho-do-dono.json tests/mutantes/v049-mutante-ancora-trecho-do-dono-2.json`: rc 0, todos `morreu`: bin/forge-mutante:1682, :959, :960, :1029, :1053, :1123, :1127, :1138, :1050, :1125 e, do delta, :1013, :1015, :1007, :1007 (recusa de controle, de caminho fora da cópia, de parte vazia ou `..`, filtro do registro vazio do `-z`).
- Caso real do PR 1219 (troca da âncora de `hooks/recibo.py`), `--conferir --todas --rev HEAD --trecho`: segue acusado (`v048-recibo-contador-hook-4.json: ... o trecho aparece 0 vezes em hooks/recibo.py`).
- Segurança aprovou o delta (b1e6b1cc).
