---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-rede-neutra-resto
commit: 046a2774df333940fae0af10f7b6d047728f9c6b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 2
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, PR 1994 (E900.1016)

Aprovado para o que o PR entrega: a busca da develop do projeto, no `forge-atualizar` e na branch automática da abertura, usa a rede do usuário. Três ressalvas recomendadas, para cartão. A conferência local (`scripts/ci-local`) está fora deste PR.

afrouxamento real: não. O diff só acrescenta restrições ao git que lê o remoto. Nas specs de mutantes antigas, os trechos acompanham o código novo; um mutante deixou de listar o teste da busca do `forge-atualizar`, que passou a usar outro caminho e segue na suíte.

- ci: 046a2774df333940fae0af10f7b6d047728f9c6b verde

## Achados

- A1 (recomendado) bin/forge-atualizar:288 · em cópia parcial, a regra deste pedido ainda não alcança o que o atualizar faz depois da busca; já era assim na develop; passos no relatório da revisão
- A2 (recomendado) bin/forge_sempre_atual.py:963 · na abertura, o registro corta o aviso em 160 caracteres e perde o fim da correção; com duas chaves na lista, corta também o comando a usar
- A3 (recomendado) bin/forge_sempre_atual.py:158 · remoto `git://`, que a develop buscava, agora não é buscado: o atualizar não diz nada e a abertura registra só o erro do git, sem correção

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O-1 ssh do usuário (config, `includeIf`, variável) | H1 a H3; `test_ssh_do_usuario` | programa da cópia | passou |
| O-2 credencial do usuário | H4; `test_https_com_a_credencial_do_usuario` | ajudante da cópia | passou |
| O-3 proxy do usuário (config e ambiente) | H5, H6; `test_proxy_do_usuario_vale` | proxy da cópia | passou |
| O-4 caminho local e apelido de endereço do usuário | H7, H8; `test_endereco_trocado_pelo_usuario_vale` | apelido só da cópia | passou |
| O-5 o que a cópia manda não roda | casos M; `test_gancho_da_copia`, `test_mapa_de_branches_da_copia`, `test_grupo_com_o_nome_do_remoto` | busca da develop | passou |
| O-6 a correção que a mensagem pede resolve a parada | F1 a F6 | chave só na cópia | passou, com A2 |
| O-7 cópia parcial | P1, P2; `test_copia_parcial_*` | leitura que busca sozinha | abertura passou; atualizar: A1 |
| O-8 quem buscava antes continua buscando | H1 a H9 | protocolo | falhou só no H9: A3 |

## Cenários e resultado real
Repositório, casa e remoto descartáveis, com a develop (`9466a7606`) e o head lado a lado. Servidor http só em 127.0.0.1; ssh por programa de teste.

| Caso | develop | head |
|---|---|---|
| H1 a H8: configuração honesta do usuário, nas duas ferramentas | chega | chega |
| H9: remoto `git://` | chega | não chega |
| F1, F3, F4: ssh, credencial ou proxy só na cópia | chega | para e diz a chave; com a chave na config do usuário, chega |
| F2: programa de envio do servidor só na cópia, igual ao padrão no teste | chega | chega |
| F5: reescrita de endereço na cópia sem relação com o `origin` | chega | para; só na config do usuário, mas ainda na cópia, segue parado; movida, chega |
| F6: apelido do `origin` só na cópia | chega | para; movido para a config do usuário, chega |
| casos M: programas indicados pela cópia | rodam em parte dos casos | nenhum roda, e a develop chega |

## Testes e provas
- `python3 -m unittest tests/test_rede_neutra_resto.py`: `Ran 15 tests`, `OK`.
- `bin/forge-mutante --cobertura --base 9466a76067c313ab4ec8d372e86dee2078be8bea`: rc=0; toda condição mudada tem mutante declarado. A execução dos mutantes é a do CI: os jobs `mutação (specs do diff)` do head passaram.
- Suíte: `gh pr checks 1994` no head, concluídos e verdes; pendente só `bateria (espera parecer)`.

`bin/forge-testes --vermelho 9466a76067c313ab4ec8d372e86dee2078be8bea --modulos test_rede_neutra_resto`:

```
vermelho: base=9466a76067c3 head=046a2774df33 módulos=test_rede_neutra_resto (restrito por --modulos)
revertidos à base: bin/forge-atualizar, bin/forge_sempre_atual.py, changelog.d/v052-rede-neutra-resto.md
contagem: não prova (passa na base)=4; prova (API ausente)=1; prova (asserção)=10
```

Os quatro que passam na base guardam o que já valia (apelido do usuário, grupo de remotos, protocolos de quem chama, proxy do usuário).

Acessibilidade: n/a (sem interface). Permissões: a rodada local foi como root, sem caso que dependa de permissão de arquivo.
