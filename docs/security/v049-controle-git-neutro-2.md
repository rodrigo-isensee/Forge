---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro-2
commit: a7277c53cd462055b800f1581ee3f4a9f23473c5
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v049 (PR 1742, estado da árvore antes e depois da suíte, E1.3963)

## Gatilhos
Gatilhos: controle do Forge (`scripts/suite-paralela.py`, a conferência da árvore pela suíte).

## Conclusão
**Veredito: reprovado.** Os cinco casos da rodada anterior e os da mesma família que o autor fechou reprovam como na develop, mas a família não acabou.

**afrouxamento real: sim.** Em 191 casos, 14 mudanças feitas durante a suíte reprovam na develop e aqui passam sem aviso, e outras 6 situações já quebradas antes da suíte, que a develop reprova, também passam. Por ordem do dono, PR que afrouxa fica parado até a decisão dele (`R-CONFORMIDADE`, `R-DECISAO`).

**No Forge de hoje a perda não aparece:** ele não tem submódulo nem arquivo com o atributo `filter` (conferi as duas contagens: zero). Ela vale para repositório que tenha um dos dois e uma cópia do script.

**Objetivo do PR: cumprido no que medi.** O programa plantado rodou na develop em 26 dos 191 casos e neste commit em nenhum.

## Achados
- A2 (bloqueante) scripts/suite-paralela.py:539 · Nove mudanças no estado do git de um submódulo reprovam na develop e aqui passam (medido). critério mudou: ordem do dono de parar o PR que afrouxa, e a família voltou depois da correção; lista de nomes não a fecha.
- A3 (recomendado) scripts/suite-paralela.py:552 · Submódulo que o git já não conseguia ler antes da suíte: a develop reprova sempre, aqui passa (cinco formas medidas). Reprovar, ou declarar no PR e levar ao dono.
- A4 (recomendado) scripts/suite-paralela.py:600 · Arquivo com filtro cujo programa ou definição na config do usuário muda durante a suíte reprova na develop e aqui passa (três casos, dois sem submódulo). Comparar a definição; o programa que muda decorre de não o rodar, e pede decisão do dono.
- A5 (recomendado) scripts/suite-paralela.py:600 · Se a cópia é subpasta do repositório, submódulo e arquivo com filtro fora dela ficam sem conferência; a develop reprova os dois. Listar a partir do topo do repositório, ou reprovar esse arranjo.
- A6 (recomendado) changelog.d/v049-controle-git-neutro-2.md:2 · O texto diz que a suíte reprova quando muda algo no repositório do submódulo, e o PR traz o rótulo `sem afrouxamento real`: nenhum dos dois corresponde ao medido. Acertar com a volta.

## Sondas
- S1 · submódulo com o arquivo de regras da config citado por caminho relativo; a regra muda durante a suíte · espera: reprova, como na develop · obtido: nenhuma reprovação
- S2 · submódulo com a pasta de pacotes de objetos por atalho; o destino some durante a suíte · espera: reprova, como na develop · obtido: nenhuma reprovação
- S3 · submódulo com `include` condicional na config; a regra que o incluído cita muda durante a suíte · espera: reprova, como na develop · obtido: nenhuma reprovação

## Detalhe dos achados
**A2.** Severidade baixa: enfraquece um controle de integridade da suíte, num arranjo raro. Bloqueia por ser perda provada na etapa que pedia não perder nada. Três causas: a config do submódulo é lida fora do contexto dele (linhas 539 e 554), o atalho só é seguido no primeiro nível (574) e o caminho citado é resolvido como texto, não como o git resolve (521 e 531). Correção mínima: deixar o próprio git, protegido, responder dentro do submódulo e dos aninhados, como propõe o A2 do review deste commit. Pelo desenho, isso deve fechar as três causas; não testei o protótipo. Condição: provar, com programa plantado, que nada roda também quando a definição vem de config incluída. Esforço M. Dono: autor do PR.

**A3.** Severidade baixa. Mesma correção do A2. A sexta situação já quebrada é o filtro obrigatório que já falhava: consequência direta de não o rodar, basta declarar.

**A4.** Severidade baixa. Dois dos três casos são a única perda que achei na própria cópia, com ela no topo do repositório e sem submódulo. Nos três, a data do arquivo também muda durante a suíte. O conteúdo do arquivo segue comparado: o que passa é só o resultado do filtro. Esforço P. Dono: autor do PR.

**A5.** Severidade baixa. O Forge roda do topo do repositório. Esforço P. Dono: autor do PR.

## Base e head lado a lado
Medição: `estado_da_arvore` e `conferir_arvore` da develop (`2ded76de5`; o script não mudou nela desde então) e deste commit, sobre a mesma mudança, em repositório de brinquedo.

| Resultado | Casos |
|---|---|
| Reprova nos dois | 103 |
| Passa nos dois | 36 |
| Só reprova aqui | 32 |
| Só reprova na develop, por mudança durante a suíte | 14 (A2: 9, A4: 3, A5: 2) |
| Só reprova na develop, por situação já quebrada antes | 6 (A3: 5, filtro obrigatório: 1) |

## Respostas às perguntas do brief
1. **Cinco casos e os da mesma família:** todos reprovam como na develop. Montei os dois grupos por conta própria, sem os cenários do autor: 12 formas do segundo.
2. **Sobra perda:** sim, A2 a A5. Worktree ligada, no submódulo, no aninhado ou na própria cópia, não perdeu nenhum caso.
3. **Programa da cópia:** nenhum rodou, com monitor, filtro, ganchos, comparador, apelido e assinatura plantados na config do submódulo e na do usuário, e monitor vindo de config incluída.
4. **Teste do atalho:** a mudança de sentido está certa. O git segue o atalho no lugar de um item do repositório dele, e o sentido antigo é que perdia. Falta caso para o atalho um nível abaixo, que é parte do A2.

## Achados da rodada anterior
- A1 (filtro na config sem arquivo que o use): corrigido. O commit durante a suíte passa, como na develop.
- A2 (cinco casos de submódulo): os cinco corrigidos; a família segue aberta (A2 acima).

## Provas executadas
- Delta lido: `f011bd2ba..a7277c53c`, no domínio só `scripts/suite-paralela.py`.
- `test_controle_git_neutro`, na minha cópia: 64 testes, OK.
- CI deste commit (run 51721784732): as dez partes da suíte, as verificações longas, a catraca e as seis specs de mutação do diff (`tests/mutantes/v049-controle-git-neutro-5.json` a `-10.json`) verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O diff não toca dependência, workflow nem credencial. Li o diff e não vi segredo; não rodei varredor de segredos. Não medi mudança na config do git do sistema durante a suíte, lacuna que o PR já declara.
