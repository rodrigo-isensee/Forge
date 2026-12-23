---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-espera
commit: 5807fe2cfedfd059a218743635b31c1dea821e15
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049, PR 1639 (P1 das cópias leves, C6b)

Etapa E1.3201. Diff lido: `7f313813..5807fe2c` (1 commit), `bin/forge-copia` (+111 −18), `tests/test_forge_copia_deps.py`, 6 specs de mutantes, fragmento `changelog.d/v049-copia-espera.md`.

## Achados
- A1 (recomendado) bin/forge-copia:574 · P1.2 (ataques L6a) dá como legítimo "duas cópias paralelas, uma espera só"; com nome aleatório e sem trava, duas cópias simultâneas da chave criam duas esperas completas. O P4.1 aceita (o P2b promove uma, o P4 apaga a outra); registrar no desenho ou testar no P2b/P4.

## Parecer
Aprovado. Segue a linha P1 da seção 3 de `docs/kanban/desenho-copia-leve-2112.md` ponto a ponto: `componentes()` e `chave_de(dados)` separados, com `pasta` e `lockfile` na chave (C7-cond-1); `locais_no_texto` sem tocar o disco (C7-cond-3); `do_modelo` devolve `(usou, chave, dados)`; `para_espera()` chamada em `instalar` depois dos comandos e antes do retorno.

- **P4.1:** o nome é `<chave>-<secrets.token_hex(8)>`, sem `getpid`; o `mkdir` é pelo fd de `deps-espera` aberto com `SEM_LINK`; o inode é conferido depois do clone; o `registro.json` é gravado por último (`.novo` e rename no fd da espera), e `completa()` só conta a espera que tem registro.
- **C7-cond-2:** `registro_valido` fecha o esquema nas 4 chaves e nos padrões do desenho; `config` fica fora do registro, como manda a revisão (o P1.6 original o tinha).
- **P1.7:** toda falha cai no `except OSError` e só avisa. Conferi que os caminhos que podem falhar (`uso_do_disco`, `conteudo`, `manifesto`, `cp`) sobem `OSError` e que um rc ruim da instalação retorna antes da espera.
- **Um comportamento** e **tamanho**: +111 linhas no código, abaixo de 150 (H1). Os nomes dizem o que fazem. `para_espera` tem cerca de 50 linhas, mas segue a ordem do desenho e é lida de cima para baixo.
- **Testes:** 9 testes novos, um por ataque do P1 (P1.1 a P1.7, P4.1, C7-cond-1, C7-cond-3). Eles chamam funções que a base não tem e, no comportamento, provam pelo ramo de falha: o `cp` falso `espera` troca a pasta no clone; o `os.rename` morto deixa a espera sem registro; o `getpid` fixo dá nomes diferentes. O ajuste do `"a1"` para o caminho da cópia em `test_modelo_noutra_montagem_nem_tenta_o_clone` corrige um falso positivo real (hex da chave contendo `a1`).
- **Mutantes:** 28 guardas nas 4 specs novas, uma por linha mudada de `if`/`and`/`elif`/`except`. `tests/mutantes/v049-copia-deps-modelo-4.json` (chave ilegível) e `-5.json` (stack sem modelo; modelo usado) foram realinhadas às linhas novas (AR-12). Os 6 jobs `mutação (specs do diff)` estão verdes no CI do head. Não refiz a mutação.
- **Regras "leitura"** (`docs/engineering/praticas.md:19-21`): nomes e duplicação estão ok. `R-NEUTRO` e `R-CUSTO` estão ok: nada de projeto, nenhum serviço pago. A segurança é parecer do `security-engineer` (`R-SEGURANCA`), que cito sem refazer.
- **Rodado aqui:** `python3 -m unittest tests.test_forge_copia_deps` deu 38 testes OK.

- ci: 5807fe2cfedfd059a218743635b31c1dea821e15 verde
run 50851920878 (headSha 5807fe2c, success); fora `bateria (espera parecer)`, que espera este parecer.
