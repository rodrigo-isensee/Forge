---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-instalar-subpasta
commit: 27a1f306ced843b64a8d5afca66a183152412791
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (E1.2379, PR 1531, revalidação da volta E1.2373)

Gatilhos: controles do Forge (`bin/forge-copia`), segredos e configuração, execução de código de dependência de terceiros na cópia.

- ci: 27a1f306ced843b64a8d5afca66a183152412791 verde

## Delta lido
`forge-check parecer delta` de 8f230903 até o head. No domínio: `stacks/node-react/instalar.json`, `stacks/node-react/pronto.md` e `docs/adr/0001-nucleo-neutro-e-pacotes-de-stack.md`. Fora do domínio, li só o que prova o A1: `tests/test_forge_copia.py` e `tests/mutantes/v049-copia-instalar-subpasta-2.json` e `-4.json`. O `bin/forge-copia` não mudou desde a rodada anterior. O commit b07a95e3, depois do Revisar-sha, toca só `docs/reviews/`.

## Achados anteriores
- A1 (bloqueante): **fechado**. O argv de `por_lockfile` em `stacks/node-react/instalar.json:1` passou a terminar com `--ignore-scripts`. Provas:
  - `Instalar.test_todo_instalar_json_usa_modo_congelado_ou_hash_e_detecta_o_lockfile` exige a flag em todo `ci` da stack (`tests/test_forge_copia.py:381`).
  - `Subpasta.test_node_react_instala_o_package_lock_com_npm_ci` fixa o argv.
  - `Subpasta.test_package_lock_em_subpasta_instala_sem_rodar_script_de_dependencia` é a sonda S1 transformada em teste.
  - O mutante de `tests/mutantes/v049-copia-instalar-subpasta-4.json` remove a flag. Apliquei-o à mão e os três testes falharam; com o arquivo restaurado, as classes `Subpasta` e `Instalar` passam (28 testes, OK).
  - `stacks/node-react/pronto.md:17` documenta que os scripts não rodam e que o build é pedido pacote a pacote (a lista permitida), como a correção mínima pedia.

## Nada novo aberto
- A flag na linha de comando tem precedência sobre a configuração do gerenciador no projeto e sobre a variável de ambiente. Por isso, um arquivo de configuração versionado na cópia não a desliga.
- Sonda extra, para tirar uma dúvida: uma dependência por repositório git local, com script de preparo que grava `$MARCA`, foi instalada com o comando novo, na versão do gerenciador desta estação. O pacote foi instalado e `$MARCA` não foi gravado, então o preparo da dependência git também não roda.
- A mudança no ADR 0001 só descreve `por_lockfile` e a pasta do lockfile achado, e não muda nenhum controle.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, esse mutante aplicado à mão, as classes de teste `Subpasta` e `Instalar` e a sonda da dependência git, sem rede. O gerenciador do comando padrão da stack continua fora do PATH desta estação. O cartão da rodada anterior (as versões antigas dele rodam os scripts das dependências) segue fora deste delta.
