---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-gc-auto-no-commit
commit: 8f70fd8616e334be1dab0b206946f326fc8b5d37
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1265, COPIA-GC-AUTO, E1.631)

- ci: 8f70fd8616e334be1dab0b206946f326fc8b5d37 verde (run 47577207707: suíte 3.12 partes 1 a 10, baterias, instalação 3.14, teto de pulados, árvore já provada; catraca run 47578157692 em pass; só `bateria (espera parecer)` pendente, à espera deste parecer)

## Gatilhos
Gatilhos: controle do Forge (bin/forge-copia, que cria as cópias dos agentes).

## Escopo lido
Diff `ce25daf5..8f70fd86`: `bin/forge-copia` (constante `SEM_GC` em :55 e o `git clone` em :448), `bin/forge-testes` (MAPA), `tests/test_forge_copia_gc.py` (3 testes), os 3 arquivos de mutantes e o fragmento do changelog. Relidos `git()` (bin/forge-copia:142), `origem_real` (:178) e a recusa de valores com `-` (:418-420). Corpo do PR 1265 lido.

## Conclusão
- Opção vinda de fora: `SEM_GC` é uma tupla constante; nenhum valor de argumento, ambiente ou arquivo entra nas chaves `-c`. A chamada é lista de argumentos sem shell (bin/forge-copia:143).
- Ordem do `--`: as chaves `-c` ficam antes do `--`, e a origem e o destino depois dele (bin/forge-copia:448); a origem continua sem poder virar opção. Defesa dupla mantida: `--origem` que começa com `-` já é recusado antes (bin/forge-copia:418-420). Sonda local: `--origem=--upload-pack=touch_<tmp>/pwn` sai com "recusado: origem começa com `-`" e o arquivo não é criado.
- Alcance de `gc.auto 0` e `maintenance.auto false`: o `-c` do `git clone` grava só no `.git/config` do clone novo. Sonda local: depois de `forge-copia clone`, o config local da origem não tem `gc.auto` nem `maintenance.auto`, e a cópia tem `gc.auto 0` e `maintenance.auto false`. A worktree não grava nada (`test_worktree_nao_grava_gc_no_config_do_repositorio_principal`). Config global e de sistema intocados.
- Efeito de segurança de desligar a limpeza: objetos inalcançáveis ficam mais tempo só na cópia local do agente (a poda padrão do git já espera duas semanas); nada vai ao remoto por isso. Crescimento de disco é de disponibilidade, coberto pelo limiar de disco já existente (`forge_disco`), e a cópia é de vida curta. Sem caminho de ataque.
- Teste: os 3 testes de `tests.test_forge_copia_gc` rodados aqui, OK (git 2.53.0). O commit da prova roda sem as chaves de `sem_manutencao` e com `GIT_TRACE` num arquivo do diretório temporário da prova; não vaza nem grava fora dele.
- Corpo do PR: sem segredo, credencial nem dado pessoal; os ataques A1 a A6 batem com os testes e o mutante M1 (mutação no CI).

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sem varredura de segredo nem de dependência pertinente: o diff não toca dependência, workflow nem credencial.
