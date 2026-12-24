---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-upgrade-para-sem-migrar
commit: 9705484dd4635c8e0cf9b157d2c423bd9751671c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049 (PR 1683, a 0.50.5 que não aplicou para o upgrade, E1.3480)

O PR fecha o defeito que diz fechar: com o settings ilegível ou fora do formato, a migração sai 1 e o `forge-upgrade` para sem gravar a versão. Nenhum bloqueante.

- ci: 9705484dd4635c8e0cf9b157d2c423bd9751671c verde

No CI do head, só a `bateria` está pendente, à espera dos pareceres; suíte (10 partes), instalação, catraca e mutação da spec do diff passaram.

Afrouxamento real: não. Duas saídas passam de 0 para 1; nenhuma passa de 1 para 0, e nada sai do mapa de testes.

## Gatilhos
Gatilhos: migrations/, bin/, segredos e configuração (`.claude/settings.json` do projeto), controles do Forge (sandbox e guarda de versão)

## Achados
- A1 (recomendado) migrations/0.50.5/migrar:32 · não explorável: settings fora do git (ignorado) falta na worktree da abertura: sai 0, a versão entra na branch e o settings real fica sem as entradas (reproduzido; já era assim na base). Correção: uma linha no LEIA.md mandando conferir o denyWrite à mão

## Sondas

## Detalhe dos achados
**A1: baixa, esforço P, dono `tech-lead`.** `bin/forge_sempre_atual.py:891` roda o upgrade numa worktree temporária da `origin/develop`, onde o arquivo ignorado não existe; o mesmo vale para outro clone que receba a versão pelo git. Não há ganho para um atacante de fora: depende de o dono do projeto ter tirado do git um arquivo que o modelo versiona, e o resultado é o de um projeto que ainda não migrou. O `LEIA.md:7` já cobre o caso vizinho, o sandbox só no `settings.local.json`.

Ataques executados em projetos temporários, com pasta de usuário própria, pelo `bin/forge-upgrade`; as duas trocas no meio, direto no `migrar`:

| Ataque | Resultado |
|---|---|
| Texto do settings na mensagem de erro (11 formas; em 10, um marcador no valor, no nome da chave ou no ponto do erro) | O marcador nunca saiu; a mensagem traz só posição, tipo do erro e nome fixo de chave. Versão não gravada em nenhuma |
| `.claude` ou settings como link, com alvo e pendurado | Saída 1, versão não gravada, alvo intacto |
| FIFO sem escritor e com escritor parado | Saída 1, versão não gravada, sem travar; no segundo, a parada vem de um erro não tratado (`migrar:89`), que também para |
| FIFO com escritor que manda um settings com o sandbox desligado | Versão gravada, e o `forge-upgrade` não termina no prazo de 8 s; pela leitura, espera na oferta do sandbox (`bin/forge-upgrade:75`) |
| Settings trocado por link depois de aberto | A gravação substitui o link; o alvo de fora fica intacto |
| `.claude` trocada por link depois de aberta | Nada é gravado fora; as entradas vão para a pasta original e a migração sai 0 |
| Settings quebrado na worktree da abertura | Saída 1, versão não gravada; pela leitura, `forge_sempre_atual.py:901` apaga a branch e a próxima abertura tenta de novo |

O FIFO com escritor e a troca da `.claude` não viram achado: quem consegue trocar esses caminhos já escreve no settings e desliga o sandbox direto, sem passar pela migração.

## Riscos aceitos e ferramentas
Nenhum risco aceito. `tests.test_migracao_0_50_5` rodado aqui: 17 testes, verde. Não testados: socket no lugar do settings (o ambiente nega criar) e settings sem permissão de leitura (a sessão é root; o teste do PR simula o caso na pasta `.claude`). O scanner de segredos não está no ambiente; o diff, lido inteiro, não traz segredo, dependência nem workflow.
