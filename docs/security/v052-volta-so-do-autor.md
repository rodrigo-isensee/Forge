---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-volta-so-do-autor
commit: 0b9ccca97c78b4e25a7897db23084a06fb7ca87a
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, a volta só entrega ao autor o que o papel dele grava (E900.1985, volta 1 do PR 2119)

Aprovado, sem achado no delta. Afrouxamento real neste head: não. No head anterior havia, e o parecer da rodada anterior errou ao dizer que não.

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; `bin/forge-check` é caminho protegido da catraca.

## Achados

## Sondas

## Volta 1: o que foi conferido
- **Delta lido:** de cf88470b4 ao head. O conserto são os commits 89ef7d804 e 66dbbb257. O commit 0b9ccca97 só traz a develop: o diff do PR contra a develop tem o mesmo sha256 em 66dbbb257 e no head, 4 arquivos.
- **Bloqueantes anteriores deste papel:** nenhum havia. Os dois do code review estão resolvidos:
  - o recomendado de outro papel voltou a sair com a marca de decisão (`bin/forge-check:6461`), e a leitura do brief o recusa enquanto ninguém decide (`bin/forge-check:11094`);
  - o recomendado incluído e barrado manteve a marca da inclusão (`bin/forge-check:6446`). A conferência da volta cobra de novo a DECISÃO TÉCNICA (`bin/forge-check:6594`) e o texto igual ao do parecer (`bin/forge-check:6634`), também com a linha de preenchimento apagada.
- **Comparação das três versões:** 32 voltas geradas para 4 papéis (três com terminal e um sem), cada uma lida pelo `forge-check brief` da mesma versão em 11 variantes, com e sem a DECISÃO TÉCNICA. São 2816 leituras por versão:

| Versão | Aprovadas | Recusas da develop que deixa de fazer |
|---|---|---|
| develop 79c8c25be | 1792 | referência |
| head anterior cf88470b4 | 1970 | 186 |
| este head | 1792 | nenhuma |

- Neste head, as linhas de forma, de escrita e de volta saíram iguais às da develop nas 2816 leituras.
- **Depois da decisão, o brief passa:** com o recomendado de outro papel decidido, a leitura aprova, e o caminho entre crases no texto do achado não vira arquivo a gravar.
- **O que não devia mudar não mudou:** a volta só com bloqueante de outro papel e a volta sem achado de outro papel saem iguais às do head anterior. As provas numeradas são iguais nas 128 voltas geradas.

## Afrouxamento real: não
Nenhuma função de conferência, regra, hook ou teste protegido mudou, e o gerador voltou a escrever as marcas que a conferência lê. O corpo do PR descreve o que o head anterior deixava passar.

Correção da rodada anterior: ela tratou a marca perdida como parada sem efeito e, no recomendado incluído, concluiu só pela leitura que a cobrança continuava. A comparação acima mostra que as duas recusas tinham sumido naquele head.

## CI do head
Execução 53291516314: as 10 partes da suíte, a instalação e a conferência da catraca verdes; na mutação, os 16 mutantes do PR morreram. Faltam só o parecer e o rótulo. Aqui rodou só `tests/test_brief_volta_do_autor.py`: 13 testes verdes.

## Limites
- O comando do selo não foi executado: o hook não o permite a este papel. A prova é a do `forge-check brief`; pela leitura, o selo chama a mesma avaliação (`bin/forge-check:13334`).
- O recomendado incluído cujo texto cita entre crases um arquivo de outro papel é recusado pela conferência de escrita, mesmo decidido. Na develop é igual; fica a recusa, nada se solta.
- O recomendado do code review sobre a escrita barrada em cópia do Forge ficou fora de propósito e não bloqueia.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, sondas locais em repositório descartável e o registro do CI; nenhuma varredura de segredos ou de dependências foi rodada aqui, e o diff não traz dependência nem configuração.

## Rodada anterior (E900.1956, head cf88470b4e947948310383856ead4c37660165f5)
Texto da rodada como foi commitado. A conclusão sobre afrouxamento e as respostas sobre a marca do recomendado estão corrigidas acima.

Aprovado, sem achado no diff. Afrouxamento real: não.

Gatilhos: nenhum da lista da `R-SEGURANCA`; `bin/forge-check` é caminho protegido da catraca.

### Respostas ao brief
- **O bloqueante que o autor não grava continua exigido?** Sim. A `conferir_volta` não mudou e cobra a marca de todo bloqueante no Entregar ou num corte (`bin/forge-check:6607`). Medido na develop e no head, com a mesma volta: sem a linha do bloqueante de outro papel, sem a do autor ou sem a sonda, as duas recusam com a mesma mensagem. Nem na develop nem no head o brief obriga alguém a acionar o outro papel; quem segura o item é o parecer reprovado, que este PR não toca.
- **A falta da marca no recomendado de outro papel solta alguma conferência?** Não. A regra que recusa `PREENCHER` é a mesma (`bin/forge-check:11091`); o que mudou foi o gerador, que não põe mais a marca nessa linha. A diferença prática: se essa fosse a única marca do brief, a develop pararia o selo até alguém mexer na linha, e o head não para. Essa parada não obrigava a decidir: com a linha do recomendado apagada, a conferência da volta responde `ok` na develop e no head. No head, a linha fica escrita, com o motivo e quem grava.
- **O recomendado incluído por escolha e barrado** também vai à lista à parte e perde a marca de incluído. Pela leitura, o pedido de DECISÃO TÉCNICA continua saindo nas decisões do brief, porque a lista que o gera não foi filtrada.
- **O caminho lido do parecer leva a leitura ou execução fora do repositório?** Não. Com caminho que sobe de pasta, absoluto, da pasta pessoal, por link, arquivo especial e texto com cara de comando, a função nova só abriu a política do hook e o manifesto do plugin na raiz; nenhum processo foi criado e o arquivo citado não foi aberto. O caminho só é resolvido e comparado.
- **Falha do hook:** hook ilegível, política inválida ou erro interno levam o achado à lista à parte com o motivo; ele não some. Se nada sobra para o autor, o brief sai com `PREENCHER` e não pode ser selado.
- **Afrouxamento real: não.** Nenhuma função de conferência, regra, hook ou teste protegido mudou; no `bin/forge-check`, só o `gerar_volta` e a função nova diferem da develop.

### O que foi conferido
- Diff inteiro contra a develop bc1dc22b0: 4 arquivos, nenhum em `hooks/`, `.github/` ou `tests/config.json`.
- `tests/test_brief_volta_do_autor.py` no head: 11 testes verdes aqui.
- CI do head (run 53283542041): as 10 partes da suíte, a instalação e a conferência da catraca verdes; na mutação, os 14 mutantes do PR morreram. Faltam só o parecer e o rótulo.

### Limites
- A falta da marca foi avaliada pela volta gerada e pela leitura da regra; o selo de um brief real não foi executado.
- As sondas de caminho rodaram num sistema só, com um repositório descartável.

### Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, sondas locais e o registro do CI; nenhuma varredura de segredos ou de dependências foi rodada aqui, e o diff não traz dependência nem configuração.
