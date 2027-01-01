---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-dispensa-igual
commit: c463704544924275daf108840904928ffba31865
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1227 (PR 2023)

Aprovado, sem achado. A resposta da dispensa é a da develop ou uma recusa a mais: a leitura do código e a comparação das duas versões concordam.

Gatilhos: controles do Forge (`tests/catraca.py`).

- ci: c463704544924275daf108840904928ffba31865 verde

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhuma das comparações abaixo achou caso em que a develop pede o rótulo e a branch dispensa. O rótulo do dono segue exigido porque o PR muda um arquivo protegido.

## Por que só aperta
- **Busca do status** (`tests/catraca.py:1595-1601`): o laço, o filtro de conta e contexto e a escolha do mais novo são os da develop. As três conferências novas (`tests/catraca.py:1602-1608`) vêm depois da escolha, não a trocam e só levantam recusa.
- **Reprovado mais novo:** a pasta recusada não encerra a busca; o reprovado que a develop via num commit anterior continua visto. Guarda provada em `test_reprovado_mais_novo_num_commit_anterior_segue_valendo`.
- **Falha fechada:** qualquer erro nas conferências novas cai na captura de `sem_os_dispensados`, que mantém o pedido do rótulo. Se o `git diff` novo falhar, a leitura do `forge-check` também recusa.
- **Contagem de usos** (`tests/catraca.py:1534-1550`): as contagens antigas não mudam e nenhum nome saiu da lista. As formas novas têm chave própria, então não compensam um uso direto novo.
- **Nome de arquivo e junção:** as duas leituras de parecer valem juntas. Modelo, subpasta recusada, variação de caixa, barra invertida, caractere de controle, arquivo apagado e ligação simbólica pedem o rótulo; a junção é lida pelo primeiro pai, como antes.

## Provas
- Comparação própria entre a develop (`d90c6f763d1f48b901024f106dec59d053b38dc2`) e a branch, em 671 histórias aleatórias (ordem de commits, pastas, nomes, junções, remoções, ligações, vereditos e status regravado): 0 casos em que só a branch dispensa e 76 em que só ela recusa.
- Contagem de usos em 810.000 pares de trechos curtos: 0 casos em que só a branch aceita.
- `tests/test_catraca_so_quando_afrouxa.py`: 26 testes, `OK`. `tests/test_catraca_dispensa_igual.py`: 12 testes, `OK`.
- CI do commit revisado: suíte, instalação e mutação verdes, inclusive as duas specs do diff. Pendentes só os checks que esperam o parecer e o rótulo.
- Spec `tests/mutantes/v048-catraca-so-quando-afrouxa-5.json`: a troca do teste que prova o fim da busca acompanha a conferência nova, e a guarda continua provada.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, testes do diff e comparação local, sem rede. A comparação usa respostas simuladas da API, não PRs reais; os números de PRs reais na descrição são do autor e não foram reproduzidos aqui. A lista de nomes contados é fechada, como o autor declara. Suíte e mutação só no CI.
