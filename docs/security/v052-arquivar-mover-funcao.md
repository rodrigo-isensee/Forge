---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-mover-funcao
commit: a1d4a00f75a2cdc37521606e98153fb6a98c5ae7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, `arquivar-historico` muda de arquivo (PR 2051, E900.1477)

Aprovado, sem achado aberto. O código é o mesmo já aprovado em `eeb9d20c707959ec20c95962dadefc6c273ef951`; o que mudou de lá para cá são dois arquivos de teste, e os dois apertam a prova. A recomendação A1 está fechada.

- ci: a1d4a00f75a2cdc37521606e98153fb6a98c5ae7 verde
- afrouxamento real: não. O corpo da função é o da base, e o arquivo de destino tem a mesma proteção da catraca que o de origem. O rótulo é pedido só porque o PR toca arquivos de controle.

## Gatilhos
Gatilhos: controles do Forge

## Sondas
- S1 · árvore sintática de `cmd_arquivar_historico`, base contra head, sem a descrição, o parâmetro `fc` e o prefixo `fc.` · espera: igual · obtido: igual; `HORA_DO_ATE` também
- S2 · `arquivar-historico` da base e do head em 7 casos (normal, `--ate` torto, ausente, por caminho, sem Histórico, nada a mover, acima do teto) · espera: mesma saída, código e arquivos · obtido: iguais nos 7
- S3 · os 7 casos com `forge_check_provas.py` e `conformidade.py` plantados na raiz, em `bin/` e em `hooks/` da outra cópia, e no caminho de busca do ambiente · espera: nenhum plantado roda · obtido: nenhum rodou, resultado igual ao da base
- S4 · `bin/forge-mutante --cobertura --base 5f60e66e7` no head a1d4a00f7 · espera: saída 0 · obtido: 0 (no head anterior era 1, com 2 condições apagadas)
- S5 · árvore descartável do head com o nome do pedido cru na mensagem de `bin/forge_check_provas.py:142`, e o teste da varredura · espera: falha e aponta a linha · obtido: 1 falha, com arquivo e linha

## Primeira rodada (eeb9d20c7), que segue valendo para o código
As sondas S1 a S3 são dela, e nada em `bin/` ou `hooks/` mudou desde então.

- **Decisão do dono:** `linha_protegida_do_hook` segue lendo o `LINHA_PROTEGIDA` do hook `conformidade`, uma fonte só. Na S2, a decisão, o brief selado, a entrega conferida e a etapa aberta ficaram no pedido.
- **Falha fechada:** sem o hook, a função devolve vazio e nada se move (`bin/forge_check_provas.py:134`). O teste novo prova o ramo com a importação falhando de verdade.
- **Trava de gravação:** é o mesmo `pedido_travado` do `bin/forge-check`, recebido pelo parâmetro. A ordem segue: o arquivo é gravado e sincronizado antes de o pedido perder as linhas.
- **Módulo de outra cópia:** o `modulo_do_bin` procura primeiro no `bin/` ao lado do script que roda, e a pasta dos hooks sai do caminho do próprio módulo, não da pasta atual nem da `--raiz` (S3).
- **Proteção do destino:** a catraca cobre `bin/forge_check_provas.py` pelo prefixo de `tests/catraca.py:51` e pede o rótulo para ele. A exigência de mutante também vale lá.
- **Outros leitores do módulo:** o `forge-fechar` e o hook `agentes` só usam o leitor. O módulo não ganhou código que rode ao ser carregado além de uma importação da biblioteca padrão e uma constante.
- **Fora da S2:** os casos de link (pedido ou pasta que é link) não entraram na comparação; o módulo de teste do PR os cobre.

A rodada deixou uma recomendação, a A1: a catraca acusava `R-QA`, porque duas condições movidas ganharam o prefixo `fc.` e contavam como guarda apagada.

## Revalidação (a1d4a00f7)
Delta lido inteiro: `tests/mutantes/v052-arquivar-mover-funcao.json` e `tests/test_forge.py`. O `forge-check parecer delta` não aponta arquivo do domínio mudado.

- **A1 fechado.** As duas `isentas` estão em `tests/mutantes/v052-arquivar-mover-funcao.json:26`. Os motivos conferem: a condição da pasta que é link segue em `bin/forge_check_provas.py:163`, com o mutante M11 de `v051-2`; a da marca de data segue em `:146`, com M7 e M8 de `v051-2`, M17 de `v051-3` e M20 de `v051-4`. As isenções valem só para os dois trechos no arquivo de origem. A catraca do head não acusa mais `R-QA`: sobram as duas linhas que pedem o rótulo.
- **A varredura de nome cru alcança o destino.** O teste lia só o `bin/forge-check`, e as mensagens movidas tinham saído da vista dele. Agora lê os dois arquivos, com a mesma lista e as mesmas exceções. O mínimo de usos do sanitizador segue em 8 na origem e é 4 no destino, que tem exatamente 4: tirar um já falha. A S5 mostra que um nome cru no destino é pego.
- **Defeito novo:** nenhum encontrado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados à mão no head os módulos de teste do arquivamento e das provas e a classe da varredura: 60 testes verdes. Suíte inteira e mutantes: CI do head. A parte 1/10 da suíte passou do prazo de 720 s na primeira tentativa, com `test_testes_tocados` em curso, e passou na segunda, no mesmo head.
