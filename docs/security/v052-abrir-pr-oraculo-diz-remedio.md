---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-oraculo-diz-remedio
commit: af52980ca8bebca71711370fadc46f0fb59178cb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052, a falta por teste de oráculo diz o remédio (PR 1809)

## Parecer
Aprovado, sem achados. **Afrouxamento real: não.**

- ci: af52980ca8bebca71711370fadc46f0fb59178cb verde

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; o parecer foi pedido no brief porque o arquivo confere o escopo do PR.

## Perguntas do brief
- **O aceite do oráculo continua igual?** Sim. A condição que decide a falta (`bin/forge-abrir-pr:211`) e a expressão dos sempre aceitos não mudaram; a função nova só devolve o sufixo do texto, depois da decisão. O oráculo segue aceito só quando declarado na linha `arquivos:`.
- **O nome do arquivo segue escapado na mensagem inteira?** Sim. O nome entra uma vez, por `mostrar(n)` (`bin/forge-abrir-pr:210`); o sufixo é texto fixo, sem trecho do nome. O nome com caractere oculto é separado antes e cai na outra falta, também por `mostrar`.
- **Afrouxamento real: não.** Nada recusado na develop passa a ser aceito.

## Conferência
- Comparação da função da develop d0779cab2 com a deste head: 2052 chamadas, com nomes de oráculo, parecidos e com caractere de controle, inversão de texto, separador Unicode, byte fora do UTF-8 e crase; quatro linhas `arquivos:` (sem o oráculo, com o nome, com a pasta, com glob); com e sem a raiz do repositório, e com patch do dono. Nenhuma diferença além do sufixo; nenhum caractere oculto ou crase cru na saída.
- Testes: `ForaDoBriefDireto` e `ArquivosDoBrief` de `tests/test_forge_abrir_pr.py`, 13 verdes nesta cópia. As asserções mudadas continuam exigindo a mensagem inteira.
- Mutantes: a spec do diff inclui a recusa do oráculo sem declaração; o check de mutação está verde no head.
- O diff não traz segredo, dependência, rede, permissão nem comando novo.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Sem risco aceito. Leitura do diff, testes e comparação locais. O `gitleaks` não está no ambiente; o diff foi lido inteiro.
