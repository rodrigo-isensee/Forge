---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-leitura-neutra
commit: 6d795d3cc6da339184f77b4e20e50d736807dc29
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052 E900.1285, PR 2026, volta 1 (leitura neutra da cópia)

Lido: só o delta de `111dd90d8e8e8bbec81abe02da313e11a5b93728` a `6d795d3cc6da339184f77b4e20e50d736807dc29` no domínio (`bin/forge-check`, `bin/forge_git.py`), com os testes e mutantes dele.

- ci: 6d795d3cc6da339184f77b4e20e50d736807dc29 verde

Fora do verde ficam só `bateria`, que espera o parecer, e `catraca`, que espera o rótulo do dono.

Gatilhos: controles do Forge (`bin/forge-check`, `bin/forge_git.py`, usados pelos hooks)

afrouxamento real: não. As chaves que voltam a valer são só dado e já valiam na develop; a dispensa do zeramento ficou mais estreita que na rodada anterior.

## Achados

## Sondas

## Detalhe dos achados
**A1 fechado** (`bin/forge-check:654`). As duas chaves do recorte esparso seguem por opção. A sonda S1 da rodada anterior, nas três formas (sem cone, com cone, com índice esparso) e lida pela ferramenta antes do git cru, volta a reprovar com "mudança fora do commit"; a cópia sem mudança sai limpa. Vale também na worktree ligada, onde o git grava o recorte na config própria dela: `status` e `diff` iguais ao git cru, e a cópia principal não é afetada. Teste: `test_copia_esparsa_acusa_o_arquivo_mudado_fora_do_recorte`.

**A2 fechado** (`bin/forge-check:667` e `:705`). Só o par `worktree list` dispensa o zeramento. O `worktree add` lê a config e não rodou o filtro da cópia. Teste: `test_worktree_add_nao_roda_o_filtro_da_copia`. Os chamadores seguem sendo só os dois `worktree list` (`:12205` e `:12472`).

**`core.attributesFile` não reabre execução.** O arquivo de atributos só dá nome a um filtro ou driver; o programa vem da config, que continua zerada por opção ou fora da vista do git. Conferido:
- 504 casos: 12 tipos de chave que rodam programa, com a chave de atributos na config da cópia, por inclusão e na config de worktree, e a chave de programa gravada antes e depois da leitura, contra 7 comandos. Nenhum programa rodou pela ferramenta. No git cru, 10 dos 12 tipos rodaram; apelido e paginador, e o gancho definido na config, não rodaram nem nele, e por isso não provam nada aqui.
- Conteúdo do arquivo de atributos trocado depois da leitura, com filtro, conversor de texto e driver de diff já na config: nenhum rodou.
- Caminho inexistente, pasta, relativo, com `~`, com quebra de linha e vazio: `status` igual ao do git cru.

A troca em `bin/forge_git.py:248` é só texto de mensagem.

Teste do diff, rodado nesta cópia: `tests/test_leitura_neutra.py`, 31 testes, todos passaram. Suíte e mutação: as do CI.

## Riscos aceitos e ferramentas
Risco aceito: só o C7, pelo dono, como na rodada anterior. Ferramentas: leitura do delta, sondas em repositórios descartáveis (git 2.53.0), `gh pr checks` e o teste acima. Não conferido na prática: os ganchos definidos na config, que só o git 2.54 em diante roda.
