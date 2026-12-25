---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-clone-indice-cego
commit: eba8ed232c6a65c9bd51796b03c607741620cf79
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052 E900.165, limpeza de clones e marca no índice (PR 1759, E900.196)

Aprovado. A reprovação em `cabb79f12a13` era só pelas três guardas sem mutante, e elas agora têm mutante declarado que o teste mata. Os dois recomendados seguem abertos e já estão na lista de ideias. Afrouxamento real: não. Comparada com a `develop`, a limpeza só ganha um motivo para o clone ficar; o código é o mesmo das sondas, em que nenhum clone que ficava na base passou a sair.

- ci: eba8ed232c6a65c9bd51796b03c607741620cf79 verde

Check-runs desse commit concluídos, sem falha: as dez partes da suíte, `catraca` e `mutação (specs do diff)` da spec deste PR.

## Achados
- A2 (recomendado) bin/forge-fechar:1090 · reproduzido: a pendência do clone marcado manda rodar `git status`, que sai sem nenhuma mudança; quem não programa pode concluir que dá para apagar e perder o trabalho escondido.
- A3 (recomendado) bin/forge-fechar:1038 · reproduzido: o `git ls-files -v` do aviso vem sem `-C <clone>`; colado fora do clone, sai 0 e não mostra a marca. O aviso também não diz o que é a letra minúscula ou `S`, nem o que fazer depois.

## Revalidação do delta
De código, `cabb79f12a13..eba8ed232c6a` muda só `tests/mutantes/v052-fechar-clone-indice-cego.json`, com quatro trocas novas; o resto são pareceres. `bin/forge-fechar` e os testes não mudaram.

`bin/forge-mutante --cobertura --base 47f44b173584100a0bc85d95b5a20c3dcc5e7b7f` no head novo: as linhas 1015, 1032, 1034, 1035, 1037 e 1039 de `bin/forge-fechar` saem `coberta`, sem nenhuma `texto sem mutante`.

Amostra numa cópia de rascunho, com as quatro trocas novas, uma por vez. Cada trecho ocorre uma vez no script e o controle sem troca passa (2 testes, OK).

| Guarda trocada | Teste declarado | Por que cai |
|---|---|---|
| 1015, sem a chamada da conferência | `test_marca_no_indice_fica` | os clones marcados são apagados e o aviso da marca não sai |
| 1032, sem o retorno do fim da leitura | `test_nome_com_quebra_de_linha_sem_marca_sai` | o clone sem marca fica, com o aviso da marca |
| 1039, recusa trocada por sucesso | `test_marca_no_indice_fica` | o aviso sai, mas os clones marcados são apagados |
| 1037, saída do `ls-files` partida na quebra de linha | `test_nome_com_quebra_de_linha_sem_marca_sai` | um pedaço do nome passa por entrada marcada e o clone fica |

A última troca, por usar um pipe, também esconde o erro do `ls-files`; o teste declarado não provoca esse erro, então cai pela quebra de linha, e o erro tem mutante próprio.

As sondas, os testes do diff e o vermelho abaixo foram rodados no head anterior e valem para este, porque o código e os testes são os mesmos.

## Perguntas do brief
1. **Cada marca fica, nas duas limpezas?** Sim. `assume-unchanged` e `skip-worktree`, com o arquivo editado ou apagado, ficam na limpeza da branch do item e na dos clones antigos, com o aviso da marca. Na base, todos saíam nas duas.
2. **Limpo sai e índice ilegível fica?** Sim. O clone limpo saiu nas duas. Com o índice trocado por lixo ou removido, o clone fica na base e no head, por causa do `status`, que já o segurava; o aviso novo não aparece nesses dois casos. A falha só do `ls-files` é coberta por `test_indice_que_nao_se_le_fica`.
3. **Quem não programa entende o aviso?** Em parte. Entende que o clone não foi apagado; não sabe qual dos dois motivos foi nem o que fazer. Ver A2 e A3.
4. **Mudou algo além do prometido?** Não. O diff acrescenta a chamada e a função nova. Clone com marca sem mudança também passa a ficar, custo declarado no PR.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Clone com marca fica (limpeza da branch) | `test_marca_no_indice_fica`, `test_marca_com_o_arquivo_apagado_ou_sem_mudanca_fica` e sonda | cada marca, as duas, arquivo apagado ou igual | passou |
| Clone com marca fica (clones antigos) | `test_faxina_dos_antigos_poupa_a_marca_no_indice` e sonda | cada marca, clone sem marca sai | passou |
| Índice dividido e sparse-checkout ficam | `test_marca_em_indice_dividido_fica`, `test_arquivo_editado_fora_do_recorte_do_sparse_checkout_fica` | formato do índice, recorte | passou |
| Índice que não se lê fica | `test_indice_que_nao_se_le_fica` e sonda | erro do `ls-files`, índice com lixo, índice removido | passou |
| Clone limpo sai | `LimparClones` e sonda | nome com quebra de linha | passou |

## Cenários e resultado real
Sondas só em repositórios de brinquedo, com `HOME` e remoto temporários, no head `cabb79f12a13` e na base `47f44b173584`. Nenhuma limpeza sobre cópia de verdade.

| Clone | Base: branch / antigos | Head: branch / antigos |
|---|---|---|
| limpo | saiu / saiu | saiu / saiu |
| cada marca, editado ou apagado | saiu / saiu | fica / fica |
| `assume-unchanged` sem mudança | saiu / saiu | fica / fica |
| índice com lixo ou removido | fica / fica | fica / fica |

Testes do diff e a classe vizinha:

```
python3 -m unittest tests.test_fechar_limpar_clone tests.test_forge_fechar.LimparClones
Ran 52 tests in 166.357s
OK
```

Vermelho antes do verde:

```
vermelho: base=47f44b173584 head=509ba7614914 módulos=test_fechar_limpar_clone (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-clone-indice-cego.md, docs/reviews/v052-fechar-clone-indice-cego.md, docs/security/v052-fechar-clone-indice-cego.md
contagem: não prova (passa na base)=28; prova (asserção)=6
test_faxina_dos_antigos_poupa_a_marca_no_indice · H=ok · B=falha · prova (asserção)
test_indice_que_nao_se_le_fica · H=ok · B=falha · prova (asserção)
test_marca_com_o_arquivo_apagado_ou_sem_mudanca_fica · H=ok · B=falha · prova (asserção)
test_marca_em_indice_dividido_fica · H=ok · B=falha · prova (asserção)
test_marca_no_indice_fica · H=ok · B=falha · prova (asserção)
```

(o sexto é o do sparse-checkout; o head `509ba7614914` só acrescenta pareceres ao commit `cabb79f12a13`.)

Mutação: a rodada é a do CI, verde no head aprovado.
