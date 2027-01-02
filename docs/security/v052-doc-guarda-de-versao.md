---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-doc-guarda-de-versao
commit: 024b96d3c15f2f97f38b27ac1bfa6cf9296568cf
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, onde a guarda de versão procura a prova (E900.1841, PR 2105)

Gatilhos: nenhum (só o manual e o fragmento do changelog; parecer pedido pelo brief)

## Achados
- A1 (recomendado) docs/hooks.md:21 · não explorável: o trecho, já antes do PR, diz que o cache `defasado` para esta versão termina com erro, mas uma só versão de correção abaixo passa com aviso (`bin/forge-check:14114`). O manual promete mais bloqueio do que há. Dizer a exceção.

## Sondas

## Parecer
**Aprovado.** As duas frases novas são fiéis ao código e não ampliam a proteção prometida.

afrouxamento real: não. Nenhum código, teste, configuração ou regra muda; o texto descreve uma procura que já existe.

- ci: 024b96d3c15f2f97f38b27ac1bfa6cf9296568cf verde

Run 53252241787: as 10 partes da suíte, a instalação e a catraca verdes; pendentes só os checks que esperam os pareceres.

### Fidelidade ao código
Conferência só por leitura; nada foi executado.

- **Cópia principal do repositório:** sempre na lista (`copias_de_estado`, `bin/forge-check:3031`).
- **Clone da área de um projeto:** a condição do texto (o `.forge/versao` ou o cache em `<P>`) é a do código (`bin/forge-check:3037`).
- **Primeira pasta com `.forge/versao`, da raiz para cima:** soma-se às outras e para no primeiro marcador (`comparar_com_o_cache_do_projeto`, `bin/forge-check:14071`).
- **O mais grave vale:** é o máximo por `GRAVIDADE_DO_CACHE`, entre os caches que existem.
- **Hook `parecer`:** chama a mesma avaliação (`hooks/parecer.py:923`), então o texto vale também para ele.

### O texto não ensina a contornar
Ele diz onde a prova é lida, o que o código público já mostra, sem indicar como calá-la. O que ele acrescenta desestimula a tentativa: mexer só na cópia de trabalho não tira a prova guardada na cópia principal, e um cache em dia não cala outro com atraso.

## Detalhe dos achados
**A1:** severidade informativa, esforço P, dono `tech-lead`. Sem caminho de ataque: a tolerância é decisão já tomada no código e aparece no aviso ao usuário. É anterior ao PR e coincide com o A2 do review; um conserto só fecha os dois.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados só `git`, `gh` e leitura. A varredura de segredos não está no ambiente local; o diff, de três linhas de texto, foi lido inteiro e não traz segredo.
