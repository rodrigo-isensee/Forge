---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-upgrade-mostra-saida
commit: 57398130d1b354f65d6503f3ff4730cecb3b37ba
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049 (PR 1690, a saída da migração que deu certo, E1.3522)

Nenhum achado. A saída da migração não consegue imitar o comando do PR para o `forge atualizar`, não manda sequência ao terminal e, nas migrações que existem hoje, não mostra segredo.

- ci: 57398130d1b354f65d6503f3ff4730cecb3b37ba verde

No CI do head, só a `bateria` está pendente, à espera dos pareceres; suíte (10 partes), instalação, catraca e mutação da spec do diff passaram.

Afrouxamento real: não. O PR só acrescenta texto à saída; a migração que falha segue parando antes de gravar a versão, e nenhum teste ou regra sai.

## Gatilhos
Gatilhos: segredos e configuração (uma migração lê o `.claude/settings.json` do projeto, e a saída dela passa a aparecer)

## Achados

## Sondas

## Detalhe dos achados
Sem achado. As três perguntas do pedido, com sondas em projetos temporários de pasta de usuário própria:

| Pergunta | Sonda | Resultado |
|---|---|---|
| Imita uma linha do programa? | Cada um dos 1.114.112 códigos Unicode antes de `gh pr create`, direto em `mostrar_saida` (`bin/forge-upgrade:130`) | Nenhum gera linha sem a marca nem linha que comece com o comando |
| O mesmo, de ponta a ponta | `forge atualizar` inteiro, com migração que imprime o comando com outra base no stdout, no stderr e depois de U+2028 e de CR | O comando mostrado é o do upgrade, com a base `develop` (`bin/forge-atualizar:522`) |
| Manda sequência ao terminal? | A mesma varredura, por categoria (controle, formato, substituto, separador, uso privado, não atribuído) | Nenhum sai cru; cada um vira `?` |
| Expõe segredo? | As migrações reais, da 0.0.0 em diante, com um marcador no `env` do settings | O marcador não sai; aparecem só nomes fixos de arquivo e de entrada |
| Volume | Migração que imprime 22 MB | Termina com 0 e grava a versão |

Limites, sem caminho de ataque:
- **Quem escreve a migração já executa código na máquina.** Ela vem do próprio Forge; a marca protege de texto do projeto que ela repita, não de migração hostil.
- **Texto do projeto que passa a aparecer:** o nome da stack lido do `CLAUDE.md` (`migrations/0.47.1/migrar-pre-envio:33`) e nomes de documento (`migrations/0.5.0/migrar:46`). São dados já versionados no projeto.
- **`mostrar_saida` não mascara credencial.** Nenhuma migração de hoje imprime uma; a que vier a imprimir valor de configuração é o defeito a barrar no review dela.
- **Alguns caracteres sem desenho passam** (por exemplo U+3164 e U+FE0F), porque contam como imprimíveis. Não movem o cursor nem tiram a marca.
- **Byte que não é UTF-8** na saída da migração para o upgrade com erro não tratado, sem gravar a versão. A leitura que falha (`bin/forge-upgrade:199`) não mudou neste PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. `tests.test_atualizar.SaidaDaMigracao` rodada aqui: 6 testes, verde. A mutação é a do CI. O scanner de segredos não foi rodado; o diff, lido inteiro, não traz segredo, dependência nem workflow.
