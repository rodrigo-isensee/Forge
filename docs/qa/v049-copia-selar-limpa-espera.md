---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-limpa-espera
commit: b26da56e388be21e9229ab0eaa64a0ef5129215d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049, `deps --selar` apaga a espera recusada ou repetida (E1.3445, E1.3468, PR 1679)

Afrouxamento real: não. O delta não tira regra, hook, catraca nem proteção de teste; ele só faz o apagar mais restrito. Os três mutantes antigos cujo trecho mudou foram reescritos na mesma guarda. O PR segue com o rótulo `afrouxa-regra`, e o corpo dele diz que não há afrouxamento.

Aprovado. A1 e A2 da 1.ª rodada (head `dced0707`) estão corrigidos. Escopo: o delta `dced0707..b26da56e` do `forge-check parecer delta`, igual ao de `d08d8d40..b26da56e` no domínio do QA: `bin/forge-copia`, o teste e duas specs de mutantes.

- ci: b26da56e388be21e9229ab0eaa64a0ef5129215d verde

## Critério → teste → resultado
CA-1 a CA-9 são os da 1.ª rodada. O delta alcança CA-4, CA-5, CA-6 e CA-9; os outros seguem pelo CI do head.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 recusada pelo conteúdo sai | `LimpaEspera.test_recusada_pelo_conteudo_sai` | esquema, JSON quebrado, JSON fundo | passou (CI) |
| CA-2 repetida sai, modelo e âncora ficam | `LimpaEspera.test_repetida_sai_e_o_modelo_e_a_ancora_ficam` | 2.ª espera da chave | passou (CI) |
| CA-3 nome fora do padrão, em escrita e chave só com um dos dois ficam | `test_fica_o_que_ainda_nao_se_decide`, `test_so_com_o_modelo_ou_so_com_a_ancora_fica` | nome com 15 hex e maiúsculas | passou (CI) |
| CA-4 erro de sistema fica | `test_erro_de_sistema_na_subpasta_fica`, `test_sem_descritor_para_a_subpasta_fica`, `test_manifesto_sem_sobe_omite_a_subpasta`; à mão | EMFILE e EIO na subpasta, subpasta 000 | passou (A1 corrigido) |
| CA-5 apaga sem seguir link | `test_link_nao_e_seguido`, `test_pasta_das_esperas_trocada_por_link_no_meio` | link dentro, espera que é link | passou (CI) |
| CA-6 a que não sai não para a rodada e segue dita | `test_falha_ao_apagar_uma_nao_para_as_outras`, `test_sobra_do_apagar_que_caiu_no_meio_e_dita`; à mão | permissão, processo morto no meio | passou (A2 corrigido) |
| CA-7 `--seco` não escreve e diz o que apagaria | `test_seco_diz_o_que_apagaria_e_nao_escreve` | chave repetida na mesma rodada | passou (CI) |
| CA-8 rodada de um projeto não toca a espera de outro | `PorProjeto.test_rodada_num_projeto_nao_apaga_a_espera_do_outro` | duas casas | passou (CI) |
| CA-9 mutante por guarda e fragmento | CI | n/a | passou |
| Volta 1: vigente sem declaração não apaga | `test_vigente_sem_declaracao_nao_apaga`; à mão | sem `conferencia`, sem `ausentes`, com modelo e âncora no lugar | passou |

## Cenários à mão
Só em pasta temporária própria, com `HOME` próprio; o estado real de `~/.forge-contrib` não foi tocado. Onde a permissão precisava valer, o `deps --selar` rodou com `setpriv` sem `dac_override` e `dac_read_search`.

| Cenário | Resultado |
|---|---|
| EMFILE no `os.listdir` e no `os.open` de `dm/@x`, EIO no `os.stat` de um arquivo dela | `ilegível (OSError ...)`, nada saiu da espera; sem o erro, `promovida` |
| subpasta 000 em espera íntegra | `ilegível (PermissionError ...)`, ficou inteira; com 755, `promovida` |
| espera recusada com `dm/` 555, duas rodadas | as duas dizem `não consegui apagar (PermissionError ...)`, o `registro.json` fica; com 755, `apagada` |
| espera repetida com `dm/` 555, duas rodadas | o mesmo, com a sobra inteira |
| processo morto (`os._exit`) depois de apagar a primeira subpasta | o `registro.json` ficou; a rodada seguinte apagou a sobra |
| vigente sem `modelo.conferencia`, com o modelo e a âncora no lugar | recusada sem apagar, também com `--seco` |

Observação, sem achado: com a vigente sem o bloco `modelo` da stack, ou sem o lockfile no `detecta`, o `--seco` dá "o registro sai do esquema; apagaria". A regra não mudou no delta, a P4.1 trata o motivo de `conferir_espera` como conteúdo, e essa vigente não promoveria a espera. O custo é refazer a instalação.

A sobra que já perdeu o lockfile ou o `manifesto.json` segue dita como `ilegível` em toda rodada até o prazo de 7 dias, fora deste PR; o corpo do PR declara.

## Vermelho antes do verde
`bin/forge-testes --vermelho d08d8d407 --modulos test_forge_copia_deps` (o `forge-testes` do plugin), saída 0:

```
vermelho: base=d08d8d4071ad head=b26da56e388b módulos=test_forge_copia_deps (restrito por --modulos)
revertidos à base: bin/forge-copia
LimpaEspera.test_erro_de_sistema_na_subpasta_fica · H=ok · B=falha · prova (asserção)
LimpaEspera.test_falha_ao_apagar_uma_nao_para_as_outras · H=ok · B=falha · prova (asserção)
LimpaEspera.test_manifesto_sem_sobe_omite_a_subpasta · H=ok · B=erro · prova (exceção)
LimpaEspera.test_sem_descritor_para_a_subpasta_fica · H=ok · B=falha · prova (asserção)
LimpaEspera.test_sobra_do_apagar_que_caiu_no_meio_e_dita · H=ok · B=falha · prova (asserção)
LimpaEspera.test_vigente_sem_declaracao_nao_apaga · H=ok · B=erro · prova (exceção)
contagem: não prova (passa na base)=116; prova (asserção)=4; prova (exceção)=2
```

## Mutação (CI do PR)
Run 51386739920, lida nos logs dos quatro jobs (merge de teste `79d31af3`: `b26da56e` sobre a develop `bdc2e194`). Os 26 mutantes das quatro specs morreram.

| Spec (`tests/mutantes/`) | Job | Linhas do log (guarda: linha de `bin/forge-copia`) |
|---|---|---|
| `v049-copia-selar-limpa-espera.json` | 158770640231 | 8 `morreu`: 886, 901, 901, 1008 (erro), 1008, 1000, 1000, 1000 |
| `v049-copia-selar-limpa-espera-2.json` | 158770640276 | 8 `morreu`: 1001, 997, 1001, 1001, 1002, 1006, 1006, 1007 |
| `v049-copia-selar-limpa-espera-3.json` | 158770640251 | 3 `morreu`: 886 (erro), 997, 1011 |
| `v049-copia-selar-limpa-espera-4.json` | 158770640232 | 7 `morreu`: 818, 478, 478 (erro), 815 (erro), 833 (erro), 895, 896 |

`bin/forge-mutante --cobertura --base 4a1ecb57` lista como cobertas as linhas de guarda mudadas: 478, 886, 895, 896, 997, 1000, 1002, 1006, 1007, 1008 e 1011.

## Resto
Acessibilidade: não se aplica (ferramenta de linha de comando). Suíte: não rodada à mão; vale o CI do head. A1 e A2 saem como corrigidos, sem cartão.
