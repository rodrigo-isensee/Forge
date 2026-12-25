---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-esparso
commit: de5712205584f68826d7d298424fc34aede99d06
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, volta de versão com checkout esparso (E900.360, PR 1784)

**Veredito:** reprovado, por um defeito de comportamento provado (A1). **Afrouxamento real: não:** nenhuma regra protegida, teste ou guarda da fábrica saiu ou ficou mais fraca no texto; o A1 é um comportamento novo do script.

Gatilhos: nenhum da lista da R-SEGURANCA; o parecer foi pedido pelo risco sobre arquivo da pessoa. O bloqueio é por defeito provado (R-REVIEW).

## Achados
- A1 (bloqueante) bin/forge-voltar-versao:78 · com o esparso ligado, o filtro da marca não cobre todo arquivo que a pessoa escondeu: num caso reproduzido, ele entra no registro da volta sem aviso; na develop, a volta parava antes de registrar
- A2 (recomendado) bin/forge-voltar-versao:78 · quando o git mantém a marca nos arquivos fora do cone, a volta os deixa de fora e ainda assim diz que terminou e sai 0; avisar quais ficaram, ou sair 1

## Sondas

## O que foi conferido
Sondas em repositório de brinquedo, com o script do head e o da base `e564fef2ee0e324383bde61a8c97f8f2872ad94c`, no git 2.53.

1. **Arquivo escondido de propósito.** Sem o esparso, fica fora do registro, como na develop. Com o esparso ligado, há um caso em que passa a entrar (A1). A sequência foi refeita inteira, com o ponto de retorno criado pela função de verdade; sem arquivo escondido, o registro sai certo.
2. **Leitura da configuração.** Não roda nada do projeto: com programas de isca na config (monitor de arquivos, paginador, editor, ganchos e apelido), a leitura não acionou nenhum. O valor lido só decide se o `--sparse` entra; os nomes passados ao `git add` são os mesmos, literais e depois do `--`.
3. **Esparso ligado sem padrões.** O registro é igual ao da develop.
4. **Mudança em aberto.** Com arquivo mudado e visível para o git, a volta continua recusando antes de mexer no projeto.

**Correção mínima do A1:** decidir pelo conteúdo guardado no ponto de retorno, e não só pela marca lida depois da restauração; o arquivo que era só da pessoa fica fora do registro e é citado na mensagem. Com teste do caso. Esforço P, dono `devops-engineer`.

## CI e mutação
No head `de5712205584f68826d7d298424fc34aede99d06`, a rodada terminou verde: suíte (10 partes), instalação, catraca e mutação das duas specs do diff. Aqui rodaram só `tests/test_voltar_versao_esparso.py` e `tests/test_atualizar_grava_git_neutro.py`: 34 testes, verdes. Nenhum deles cobre o A1.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais. O comportamento em git anterior ao 2.53 não foi reproduzido.
