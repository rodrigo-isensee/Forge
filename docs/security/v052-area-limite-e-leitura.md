---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-area-limite-e-leitura
commit: baf8e189cc80fdd854a0c297f6dd7ceae806408c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052, E900.96 (PR 1744)

Aprovado, sem achados. Nome de arquivo fora do UTF-8 volta a ser salvo e continua passando pela conferência de tipo, tamanho e credencial. A leitura anterior, do commit `49544236c`, vale para este head.

Gatilhos: controles do Forge (`bin/forge-check`), segredos e configuração (busca de credencial antes de salvar a área).

- ci: baf8e189cc80fdd854a0c297f6dd7ceae806408c verde

## Achados

## Sondas

## Delta lido
De `49544236c` a `baf8e189c`: a forma de ler o nome na lista do índice e a conta "e mais N" nos avisos, em `bin/forge-check`; os testes e as specs de mutação que as acompanham. A rodada anterior não tinha achado aberto.

## O que foi conferido
- **As duas leituras do nome:** a que guarda os bytes só escolhe o que entra no preparado (`bin/forge-check:7573-7575`). A outra só serve ao texto do aviso. Nenhuma conferência procura o arquivo pelo nome: tipo e tamanho vêm do objeto preparado (`bin/forge-check:7502-7515`), e a credencial é buscada na diferença inteira do preparado (`bin/forge-check:7518-7539`). O que se confere é o que o commit grava, com os bytes originais do nome.
- **Nomes que ficam iguais no aviso:** com dois arquivos cujo nome impresso é o mesmo, um limpo e outro com credencial falsa ou acima do limite, o salvamento é recusado.
- **Medição:** 35 casos em áreas descartáveis: oito formas de nome (latin-1, controle, quebra de linha, marca de direção, espaço especial e comum) com credencial, credencial em dois bytes por letra, arquivo grande e atalho, mais os dois pares de nomes iguais e um arquivo já salvo que muda depois. Os 35 foram recusados, e nada foi enviado.
- **Avisos:** trazem nome, linha e tipo, nunca trecho do conteúdo. Nos 35 casos a credencial falsa não apareceu na saída, nenhum caractere de controle do nome chegou a ela e o aviso ficou em uma linha só. "e mais N" acrescenta só um número (`bin/forge-check:7542-7543`).
- **Filtro do git na config pessoal:** o delta não toca esse caminho. Limite e busca seguem olhando o conteúdo preparado, que é o que se salva e envia.
- **Ordem:** todas as recusas continuam antes do commit e do envio (`bin/forge-check:7585-7597`).

## Tabela de guardas
Conferida à mão contra o código. As quatro guardas novas têm mutante e teste que cai por causa dele: o nome lido em bytes, o arquivo apagado que sai do que é salvo e os dois lados da conta de cinco. Os três mutantes refeitos deixam o programa seguir com um valor plausível, prova mais forte que a anterior. Nas specs do PR 1739 só mudou o trecho que acompanha a linha. Nenhum mutante saiu.

## Há afrouxamento real de controle?
**Afrouxamento real: não.** A única recusa que deixa de acontecer é a do nome fora do UTF-8 na raiz, que não protegia nada: era efeito de o nome voltar ao git com outros bytes. Esses arquivos passam pelas mesmas conferências dos demais. Nenhuma condição de recusa mudou, e nenhuma asserção de teste foi retirada.

## CI e testes
No commit revisado, as 10 partes da suíte, a instalação, as baterias e as cinco specs de mutação terminaram verdes. A conferência da catraca falhou na primeira execução e passou na seguinte, no mesmo commit. Falta o rótulo do dono. Os 27 testes do arquivo tocado passam também aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sonda local em áreas descartáveis e os testes do arquivo tocado. Suíte e mutação não rodaram aqui, só no CI.
