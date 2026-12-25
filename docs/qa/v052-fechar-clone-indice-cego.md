---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-clone-indice-cego
commit: cabb79f12a1389872c464e2833fb747553c637e1
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052 E900.165, limpeza de clones e marca no índice (PR 1759, E900.196)

Reprovado só pela declaração de mutantes (A1). O comportamento prometido está certo e não pede mudança de código. Afrouxamento real: não. Comparada com a `develop`, a limpeza só ganha um motivo para o clone ficar; nas sondas, nenhum clone que ficava na base passou a sair.

- ci: cabb79f12a1389872c464e2833fb747553c637e1 verde

Check-runs desse commit concluídos, sem falha: as dez partes da suíte, `catraca` e `mutação (specs do diff)` da spec deste PR.

## Achados
- A1 (bloqueante) bin/forge-fechar:1015 · critério mudou: no QA, guarda sem mutante bloqueia (skill qa-testing). Faltam mutantes para a chamada (1015), o fim da leitura (1032) e a recusa (1039). Declarar no JSON do PR; à mão, os testes já reprovam as três trocas.
- A2 (recomendado) bin/forge-fechar:1090 · reproduzido: a pendência do clone marcado manda rodar `git status`, que sai sem nenhuma mudança; quem não programa pode concluir que dá para apagar e perder o trabalho escondido.
- A3 (recomendado) bin/forge-fechar:1038 · reproduzido: o `git ls-files -v` do aviso vem sem `-C <clone>`; colado fora do clone, sai 0 e não mostra a marca. O aviso também não diz o que é a letra minúscula ou `S`, nem o que fazer depois.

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
Sondas só em repositórios de brinquedo, com `HOME` e remoto temporários, no head e na base `47f44b173584`. Nenhuma limpeza sobre cópia de verdade.

| Clone | Base: branch / antigos | Head: branch / antigos |
|---|---|---|
| limpo | saiu / saiu | saiu / saiu |
| cada marca, editado ou apagado | saiu / saiu | fica / fica |
| `assume-unchanged` sem mudança | saiu / saiu | fica / fica |
| índice com lixo ou removido | fica / fica | fica / fica |

Testes do diff e a classe vizinha no head:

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

(o sexto é o do sparse-checkout; o head `509ba7614914` só acrescenta pareceres ao commit revisado.)

Mutação: a rodada é a do CI, verde. `bin/forge-mutante --cobertura --base 47f44b173584100a0bc85d95b5a20c3dcc5e7b7f`:

```
texto sem mutante · bin/forge-fechar:1015 · [ "$e" != fim ] || indice_sem_marca || return 0
coberta · bin/forge-fechar:1034
coberta · bin/forge-fechar:1035
coberta · bin/forge-fechar:1037
```

Sonda à mão, numa cópia do rascunho, para as três linhas do A1: sem a chamada, `test_marca_no_indice_fica` falha; sem o retorno do fim da leitura, `test_nome_com_quebra_de_linha_sem_marca_sai` falha; com a recusa trocada por sucesso, `test_marca_no_indice_fica` falha. A correção é só declarar os mutantes.
