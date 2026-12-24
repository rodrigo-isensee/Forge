---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-ancora-orfa
commit: 7275cc555fd34a274a8bf5abd1f1e935b93245cf
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-24
---
# QA: v049-copia-ancora-orfa, volta 1 (E1.3770, PR 1707)

Revalidação do delta desde `fee165d2c56a998e778a0ca89f0b285bf0f7f4e1`.

**A1: fechado. A2: fechado.** Dois achados baixos novos, recomendados, viram cartão.

## Para o dono
**afrouxamento real: não** (na rodada anterior: sim)

A chave já selada voltou a recusar conteúdo diferente. A âncora sem modelo só dá lugar à espera que guarda a mesma árvore (caminho, tipo, modo, tamanho, sha256 e alvo do link; o mtime não conta), e só sai quando a nova entra por cima. O teste que tinha sido apagado, `Promover.test_p2_7_ancora_existente_nao_e_trocada`, voltou e passa. O que a base recusava e o head aceita é a mesma árvore com outro mtime, que é o pedido da E1.3550.

- ci: 7275cc555fd34a274a8bf5abd1f1e935b93245cf verde

## Achados
- A3 (recomendado) bin/forge-copia:999 · morte ou Ctrl-C entre gravar a .novo e o rename final não se recupera sozinho: a .novo fica e a chave recusa dali em diante; morrendo após o rename da espera, o modelo fica com a âncora velha e as cópias instalam a própria. A .novo presa já ocorre na base.
- A4 (recomendado) bin/forge-copia:612 · o para_espera recusa chave com âncora: apagado o modelo, não nasce espera nova, e a recuperação só alcança espera que já existia. Hoje latente (ESPERA_AUTOMATICA desligada) e igual na base.

## A1 e A2
Sondas próprias, `deps --selar` real com `--seco` antes, sobre a chave promovida de verdade e com o modelo apagado.

| Montagem (manifesto refeito) | head `7275cc555` | base `5b9de9bec` | volta anterior `fee165d2` |
|---|---|---|---|
| um arquivo a mais (a do A1) | recusa "a espera difere", âncora intacta, sem modelo | recusa "já existe" | promove |
| mesmo tamanho e mtime, um byte diferente | recusa | não sondado | não sondado |
| modo diferente; pasta vazia a mais | recusa | não sondado | não sondado |

- A1: **fechado**. `--seco` e execução dizem a mesma recusa.
- A2: **fechado**. Com a `.novo` presa e duas esperas da chave, `--seco` e execução imprimem as mesmas duas recusas, sem falar em apagar a âncora, e ela fica.
- Duas esperas, a diferente antes ou depois da boa: a boa promove, e o `--seco` diz o mesmo que a execução.

## Caso comum (o defeito que o PR veio corrigir)
- Espera nascida de uma instalação própria em outra cópia (`para_espera`), com todos os mtimes diferentes: `--seco` diz "promoveria ... apagaria a âncora órfã", a execução promove, o modelo bate com a âncora nova e a cópia nova usa o modelo. **Resolvido.**
- Para essa espera nascer, a sonda tirou a âncora do lugar durante o `para_espera` e a devolveu: é o limite do A4.
- Dois `npm ci` reais (offline, dependência em tarball, npm 11.21.3) do mesmo lockfile: 7 itens, iguais sem o mtime e diferentes com ele. É uma amostra pequena; instalação que grave conteúdo variável seria recusada, e a chave seguiria presa, como na base.

## Recuperação depois de falha ou morte
Com outro mtime na espera, como numa instalação real, salvo na primeira linha.

| Interrupção | Âncora | Rodada seguinte |
|---|---|---|
| rename da espera falha (EXDEV) | intacta; `.novo` sai | **recupera**: promove, e a cópia usa o modelo |
| morte antes do `promover` | intacta | **recupera** |
| morte ou Ctrl-C depois da `.novo` | intacta | **não recupera**: `FileExistsError` (A3) |
| rename final da âncora falha (EIO) | a velha fica | **não recupera**: modelo sem par; a cópia instala a própria (A3) |
| morte depois do rename da espera | a velha fica | **não recupera**, idem (A3) |

Em nenhum caso a cópia aceitou modelo que não batesse com a âncora. A base, sem âncora órfã, também prende a chave na morte depois da `.novo` (sondado). `test_morte_no_meio_da_promocao_deixa_a_ancora` guarda que a âncora fica, mas apaga a `.novo` à mão e não roda a rodada seguinte.

O A3 não bloqueia: exige interrupção numa janela curta, erra para o lado fechado (instalação própria) e o desenho deixa essa sobra para o P4.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.3743: a chave selada não recebe outro conteúdo | `AncoraOrfa.test_chave_selada_nao_recebe_outro_conteudo` e sonda | arquivo a mais | passou |
| E1.3743: só a lista igual sai | `test_ancora_que_difere_em_qualquer_campo_recusa` | cada campo, não lista, nulo | passou |
| Âncora ilegível recusa | `test_ancora_que_nao_se_le_recusa` | link, pasta, FIFO, JSON quebrado e fundo | passou |
| A que sai é a comparada | `test_ancora_trocada_depois_de_lida_nao_sai` | trocada, reescrita | passou |
| E1.3550: a mesma árvore promove de novo | `test_modelo_apagado_pelo_agente_a_chave_promove_de_novo` e sonda do caso comum | outro mtime | passou |
| Falha no meio deixa a âncora e a rodada seguinte promove | `test_promocao_que_falha_deixa_a_ancora` e sonda | rename da espera | passou |
| Morte no meio deixa a âncora | `test_morte_no_meio_da_promocao_deixa_a_ancora` e sonda | depois da `.novo`, depois do rename | passou; sem recuperação (A3) |
| `--seco` diz o mesmo que a execução | `test_seco_diz_e_nao_apaga`, `test_novo_preso_deixa_a_ancora_e_o_seco_diz_igual` | duas esperas | passou |
| "Não afrouxa" | `Promover.test_p2_7_ancora_existente_nao_e_trocada` | âncora `[]` | passou |

Acessibilidade e E2E não se aplicam (comando de terminal sem tela).

## Vermelho antes do verde
`bin/forge-testes --vermelho <base> --modulos test_forge_copia_deps`, rc=0 nas duas rodadas; nenhum teste cai no HEAD. Linhas que provam e contagem, da saída:

```
vermelho: base=fee165d2c56a head=7275cc555fd3 módulos=test_forge_copia_deps (restrito por --modulos)
AncoraOrfa.test_ancora_que_difere_em_qualquer_campo_recusa · H=ok · B=erro · prova (exceção)
AncoraOrfa.test_ancora_que_nao_se_le_recusa · H=ok · B=erro · prova (exceção)
AncoraOrfa.test_ancora_trocada_depois_de_lida_nao_sai · H=ok · B=erro · prova (exceção)
AncoraOrfa.test_chave_selada_nao_recebe_outro_conteudo · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_modelo_que_aparece_depois_da_olhada_nao_diz_que_a_ancora_saiu · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_morte_no_meio_da_promocao_deixa_a_ancora · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_novo_preso_deixa_a_ancora_e_o_seco_diz_igual · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_promocao_que_falha_deixa_a_ancora · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_so_o_nome_de_ancora_sai · H=ok · B=erro · prova (API ausente)
EsperaVencida.test_so_modelo_so_ancora_e_erro_de_sistema_saem_com_mais_de_7_dias · H=ok · B=falha · prova (asserção)
LimpaEspera.test_so_com_o_modelo_ou_so_com_a_ancora_fica · H=ok · B=falha · prova (asserção)
Promover.test_p2_7_ancora_existente_nao_e_trocada · H=ok · B=falha · prova (asserção)
Promover.test_seco_preve_o_que_ja_existe · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=137; prova (API ausente)=1; prova (asserção)=9; prova (exceção)=3

vermelho: base=5b9de9bec049 head=7275cc555fd3 módulos=test_forge_copia_deps (restrito por --modulos)
AncoraOrfa.test_ancora_que_difere_em_qualquer_campo_recusa · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_ancora_que_nao_se_le_recusa · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_ancora_trocada_depois_de_lida_nao_sai · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_chave_selada_nao_recebe_outro_conteudo · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_modelo_apagado_pelo_agente_a_chave_promove_de_novo · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_morte_no_meio_da_promocao_deixa_a_ancora · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_novo_preso_deixa_a_ancora_e_o_seco_diz_igual · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_promocao_que_falha_deixa_a_ancora · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_seco_diz_e_nao_apaga · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_so_o_nome_de_ancora_sai · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=140; prova (API ausente)=1; prova (asserção)=9
```

## Mutantes
A rodada local não executou (3 tentativas, rc=2, `CPU estrangulada no cgroup`). A evidência é o log dos 6 jobs de mutação do run do `commit:`, `base=f67f69b2170c86b29af6663d409a55ce5309e1c5 rev=aa714bc99bae` (o commit de merge do PR): 48 de 48 morreram, alguns por erro do teste sob o mutante com o controle verde.

- `tests/mutantes/v049-copia-ancora-orfa.json`, `-2.json` e `-3.json`: 8 de 8 cada, nas guardas de `bin/forge-copia:902` a `:1073`.
- `v049-copia-selar-diz-certo.json`, `v049-copia-selar-limpa-espera.json`, `v049-copia-selar-promove.json`: 8 de 8 cada.

`bin/forge-mutante --cobertura --base 5b9de9bec049b4c2dbe1da91ad17ba3533bfb911`, rc=0, toda condição mudada coberta. Com `--base fee165d2`, rc=1 só pela linha `apagada` (o `S_ISDIR` que saiu junto com a função trocada); as novas estão cobertas.

## Não verificado
Rodada do `deps --selar` fora do sandbox numa máquina real, com modelo de projeto de verdade. Os pareceres de review e segurança desta volta chegaram à branch durante a revalidação e não foram lidos.
