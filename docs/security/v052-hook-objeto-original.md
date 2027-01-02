---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-hook-objeto-original
commit: 3e9e9c17e0d307363e3b2530ffdf9cccee14ee59
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, o hook lê o objeto original (PR 2112, E900.1898)

**Aprovado.** A trava do parecer de item passa a decidir pelo objeto original do git, como o remoto o tem. Nenhum achado no diff.

- afrouxamento real: não. Motivo em "O caso em que a resposta muda".
- CI do `commit:`: verde, com as dez partes da suíte, a instalação e a mutação do diff. Pendentes só os dois checks que esperam o parecer e o rótulo.

## Gatilhos
Gatilhos: controle do Forge (`hooks/conformidade.py`, a leitura que acorda a trava da M20.1).

## Achados

## Sondas

## Detalhe dos achados
**O diff.** `hooks/conformidade.py:376` soma ao ambiente da leitura a mesma constante que a conferência da promoção já usa (`hooks/parecer.py:1031`). O único uso é `hooks/conformidade.py:3783`. As duas camadas contra transporte continuam iguais. A leitura de `bin/` que decide o mesmo ponto já era pelo objeto original (`bin/forge_pareceres.py:33`), então o hook e a ferramenta agora concordam.

**Esconder a lista.** Com a lista no original, a recusa se manteve em todas as formas sondadas de substituição de objeto, de enxerto, de variável de ambiente e de configuração que religa a substituição. Na base, parte delas mudava a decisão; no head, nenhuma.

**Inventar a lista.** Sem a lista no original, nenhuma das formas sondadas (objeto, enxerto e variável de ambiente) acorda a trava.

**O caso em que a resposta muda** (`tests/test_hook_objeto_original.py:52`): a cópia mostra uma lista que o original não tem; antes recusava, agora aceita. Não é afrouxamento real e não bloqueia:
- sem a lista na develop nem no `HEAD` originais, a virada não chegou, e a resposta prevista na M20.1 é a trava dormir; a recusa anterior era um falso positivo criado pela própria cópia;
- quem troca o objeto não ganha nada: a mesma cópia, sem a troca, já era aceita antes e depois deste PR;
- no sentido que importa, com a lista no original, a mudança só aperta.

## Limite conhecido
A trava local lê só a cópia, e quem decide é o servidor, como a descrição de `lista_fechada` já diz (`hooks/conformidade.py:3777`). Este PR não muda esse limite. As outras leituras do git foram conferidas; o resultado foi ao relatório da etapa, e nenhuma é criada nem piorada aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito novo. Leitura do código, `tests.test_hook_objeto_original` (3 testes verdes aqui) e sondas com o hook de verdade, no head e na base, só em repositórios temporários. As varreduras de segredo, análise estática e workflow não foram rodadas nesta etapa: lacuna; o diff não toca workflow nem dependência.
