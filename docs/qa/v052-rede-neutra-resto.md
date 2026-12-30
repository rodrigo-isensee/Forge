---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-rede-neutra-resto
commit: ce3398c8fd01c10e6fdbdbb5b4734d47b3b5eafc
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-30
---
# QA: v052, PR 1994, revalidação (E900.1033)

Aprovado. Só o delta desde `046a2774d`. As três ressalvas da rodada anterior estão tratadas: a cópia parcial no `forge-atualizar`, o fim da correção cortado no registro da abertura e o remoto `git://` sem aviso. Ficam duas ressalvas baixas, recomendadas, para cartão. A conferência local (`scripts/ci-local`) está fora deste PR.

afrouxamento real: não. O delta acrescenta restrições (mais uma chave de endereço recusada; a leitura local não busca sozinha com o endereço trocado; sem os arquivos, não mescla nem troca de branch) e muda mensagens. Nas specs de mutantes antigas, os trechos acompanham o código novo; nenhum teste saiu nem perdeu asserção.

- ci: ce3398c8fd01c10e6fdbdbb5b4734d47b3b5eafc verde

## Achados

- A4 (recomendado) bin/forge-atualizar:274 · com `diff.orderFile` apontando para arquivo ausente, a leitura nova falha em cópia comum: o atualizar para e diz que faltam arquivos, a develop atualizaria, e seguir a mensagem não resolve
- A5 (recomendado) bin/forge-atualizar:282 · em cópia parcial, quando a causa é o programa de envio definido na cópia, a mensagem manda conferir a conexão e não diz qual chave mover

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O-1 ssh, credencial e proxy do usuário na cópia comum | H1 a H8; `test_ssh_do_usuario`, `test_https_com_a_credencial_do_usuario`, `test_proxy_do_usuario_vale` | programa da cópia | passou |
| O-2 cópia parcial, avanço da develop | cenários P de avanço; `test_copia_parcial_avanco_da_develop` | rede boa, caindo depois da busca | passou |
| O-3 cópia parcial, mesclagem na branch do upgrade | cenários P de mesclagem; `test_copia_parcial_mesclagem_na_branch_do_upgrade` | rede boa, caindo depois da busca | passou |
| O-4 cópia parcial, troca de branch | cenários P de troca; `test_copia_parcial_troca_para_a_develop`, `test_atualizar_sem_develop_local_nao_para` | nada começa sem os arquivos | passou |
| O-5 cópia comum sem mudança de comportamento honesto | cenários C | rede fora depois da busca | passou, com A4 |
| O-6 seguir a mensagem resolve | F1 a F6, seguimento dos cenários P, avisos com uma e várias chaves | chave só na cópia; registro de 160 caracteres | passou, com A4 e A5 |
| O-7 endereço trocado pela cópia, incluído o segundo endereço | `test_segundo_endereco_da_copia`, `test_leitura_local_com_o_endereco_trocado_nao_busca` | chave só na cópia | passou |
| O-8 `git://` e ajudante próprio, nas duas ferramentas | H9, avisos com `git://`; `test_transporte_que_o_forge_nao_busca` | protocolo | passou |

## Cenários e resultado real
Repositório, casa e remoto descartáveis, com a develop (`9466a7606`) e o head lado a lado. Servidor http e `git://` só em 127.0.0.1; ssh por programa de teste. A cópia parcial é um clone real com filtro de conteúdo. A troca de branch repete o `git switch` do `forge-upgrade`, sem rodar a atualização.

| Caso | develop | head |
|---|---|---|
| Parcial, sem chave, rede boa: avanço, mesclagem, troca | conclui | conclui |
| Parcial, sem chave, rede caindo: avanço | árvore suja, sem aviso | árvore limpa, avisa; com a rede de volta, conclui |
| Parcial, sem chave, rede caindo: mesclagem | anuncia conflito que não existe e desfaz | não mescla, avisa; o `git merge origin/develop` depois conclui |
| Parcial, sem chave, rede caindo: troca | a troca falha e deixa a árvore suja | para antes, árvore limpa; rodar de novo conclui |
| Parcial, programa indicado pela cópia | roda | não roda; conclui com a rede do usuário, ou para e, movida a chave, conclui |
| Parcial, rede fora desde o começo | n/a | segue com a develop que já está na cópia, árvore limpa |
| Comum, com e sem chave na cópia, rede boa ou caindo depois da busca | conclui; com chave, roda o programa em parte dos casos | conclui, sem rodar o programa |
| Comum, `diff.orderFile` para arquivo ausente, troca | conclui | para (A4) |
| H1 a H8 nas duas ferramentas | chega | chega |
| `git://` e ajudante próprio | `git://` chega | não chega; as duas ferramentas dizem o que fazer, e `git remote set-url` para http ou ssh resolve |
| Uma chave de rede só na cópia | chega | para e diz a chave; movida, chega |
| Cinco chaves de rede | n/a | a instrução aparece inteira; a abertura corta a lista; neste caso, mover a primeira chave lida bastou |
| Endereço trocado pela cópia (duas chaves) | n/a | para e diz as chaves; movidas, chega |

## Testes e provas
- `python3 -m unittest tests/test_rede_neutra_resto.py`: `Ran 24 tests`, `OK`.
- `bin/forge-mutante --cobertura --base 046a2774df333940fae0af10f7b6d047728f9c6b`: rc=0; toda condição mudada tem mutante declarado. A execução dos mutantes é a do CI: os jobs `mutação (specs do diff)` do `commit:` passaram.
- Suíte: check-runs do `commit:` concluídos e verdes; falham só `bateria` e `bateria (pareceres)`, que esperam o parecer.

`bin/forge-testes --vermelho 046a2774df333940fae0af10f7b6d047728f9c6b --modulos test_rede_neutra_resto`:

```
vermelho: base=046a2774df33 head=ce3398c8fd01 módulos=test_rede_neutra_resto (restrito por --modulos)
revertidos à base: bin/forge-atualizar, bin/forge_sempre_atual.py, changelog.d/v052-rede-neutra-resto.md, docs/qa/v052-rede-neutra-resto.md, docs/reviews/v052-rede-neutra-resto.md, docs/security/v052-rede-neutra-resto.md
contagem: não prova (passa na base)=15; prova (API ausente)=1; prova (asserção)=8
```

Entre os testes novos, só `test_atualizar_sem_develop_local_nao_para` passa na base: guarda o que já valia.

Passos de A4: cópia comum com a develop local diferente da branch atual; `git config --global diff.orderFile` para um caminho que não existe; rodar o atualizar. Sugestão, não testada: a leitura nova ignorar a ordem configurada.

Acessibilidade: n/a (sem interface). Permissões: a rodada local foi como root, sem caso que dependa de permissão de arquivo.
