---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-espera-desligada
commit: 12034d82aaf6fe841063ec844dec9c3ae01fcb37
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049-copia-espera-desligada (PR 1665, E1.3413)

Aprovado, sem achado. Li o diff inteiro de `fdfd46634` a `12034d82a`. O PR reduz superfície: a instalação da cópia deixa de escrever em `deps-espera`.

## Gatilhos
Gatilhos: controle do Forge (classe C), escrita em pasta compartilhada entre cópias (`deps-espera`).

## Achados

## Sondas

## Perguntas do brief
- **Algum caminho de `instalar` ainda cria `deps-espera`? Não.** `para_espera` (`bin/forge-copia:588`) é a única função que cria a pasta, e o único chamador é `:690`, atrás de `if chave and ESPERA_AUTOMATICA` (`:689`), com a constante em `False` (`:661`). Os dois `--instalar` do `main` (`:1935` e `:1960`) passam por `instalar`. Teste: `test_instalar_nao_cria_espera` (`tests/test_forge_copia_deps.py:355`).
- **O agente liga a criação por ambiente, config ou arquivo da cópia? Não.** O nome só aparece na definição e na condição; não há `globals()`, `setattr`, `eval`, `exec` nem `importlib` no arquivo, e o ambiente lido não chega à constante. O `instalar.json` vem da pasta do próprio `forge-copia` (`stacks`, `:639`), não da cópia, e nenhum campo dele a alcança.
- **E se o agente rodar um `forge-copia` editado por ele?** Cria a espera, mas isso ele já faz à mão, porque a pasta é gravável no sandbox. Não há ganho: a barreira é a conferência do `deps --selar`, fora do sandbox, que não mudou.
- **A espera que já existe no disco segue conferida como antes? Sim.** Comparei a árvore sintática das 104 funções entre a base e o head, sem as docstrings: só `instalar` mudou. `selar`, `selar_esperas`, `conferir_espera`, `promover` e `registro_valido` são idênticas, e as classes de teste `Selar` e `Promover` passam.

## Ataques P1 depois da troca para a chamada direta
Nenhuma prova se perdeu. `direto` (`tests/test_forge_copia_deps.py:344`) chama a mesma `para_espera`, com os dados de `componentes` e a chave de `chave_de`, como a instalação fazia.
- P1.1 e P4.1 (registro por último, nome aleatório): `test_sem_modelo_a_propria_vai_a_espera_completa_antes_de_voltar`. O "antes de voltar" não tem mais objeto com a chamada desligada.
- P1.2 e P1.3 (pid igual, morte no meio): `test_espera_sem_registro_nao_conta_e_o_nome_nao_vem_do_pid`, que já usava a chamada direta.
- P1.4 (link): `test_deps_espera_como_link_nao_e_seguida`, mais forte, porque agora também exige o aviso de falha.
- P1.5 (disco, chave com modelo, segunda cópia): `test_disco_acima_do_limiar_ou_chave_com_modelo_nao_cria_espera` e `test_segunda_copia_da_chave_nao_cria_outra_espera`.
- P1.6 (registro fora do esquema): `test_registro_fora_do_esquema_nao_cria_espera`, com os mesmos casos.
- P1.7 (clone falho, cortado, trocas): `test_falha_da_espera_so_avisa_e_nao_deixa_metade`, com os quatro modos. Saiu só a prova de que a falha da espera não derruba o `--instalar`, caminho que hoje não roda; é o A1 do review, para o PR que religar.

## Execução
- `python3 -m unittest tests.test_forge_copia_deps` no head: 100 testes, OK.
- Mutantes das cinco specs `tests/mutantes/v049-copia-espera*.json`, aplicados um a um numa cópia descartável: 29 de 29 mortos. O CI deste PR só roda duas dessas specs; as outras três, que cobrem link, nome aleatório e esquema, também seguem mortas com os testes novos.
- O mutante removido provava que a instalação chama a espera, o oposto do comportamento de agora.

- ci: 12034d82aaf6fe841063ec844dec9c3ae01fcb37 verde

## Riscos aceitos e ferramentas
- Riscos aceitos: nenhum. O A3 do parecer da espera (`docs/security/v049-copia-espera.md`: disco ocupado sem limpeza) deixa de crescer com este PR. As esperas já criadas por versões da `develop` continuam no disco, como o PR declara; não é caminho de ataque.
- Ferramentas: revisão estática manual, testes e mutantes do arquivo. Não rodei varredura de segredo nem de dependência: o diff não toca segredo, dependência nem workflow.
