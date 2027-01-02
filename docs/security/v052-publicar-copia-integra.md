---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-publicar-copia-integra
commit: 4611ef82cb61b0dc294c5403b89da7d05823f9db
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, conferência da cópia antes de publicar a aprovação (PR 2102, E900.1821)

- ci: 4611ef82cb61b0dc294c5403b89da7d05823f9db verde

Diff lido: `c354a155ea09ec18eeeac0bdd1fd8d2c50d20e7e..4611ef82cb61b0dc294c5403b89da7d05823f9db`.

Gatilhos: nenhum da lista da `R-SEGURANCA`; o parecer foi pedido no brief porque o arquivo decide a publicação de pareceres.

## Parecer
**Aprovado**, sem achado bloqueante. A mudança só acrescenta uma recusa, antes de qualquer gravação no PR (`bin/forge_pareceres.py:787`).

afrouxamento real: não. Nenhuma recusa, regra ou teste existente saiu, e as outras leituras do git seguem com o prazo de 30 s.

## Conferido
Sonda própria, com o `publicar` deste head, o GitHub trocado por um falso e repositórios descartáveis.

| Caso | Resultado |
|---|---|
| cópia sã, com objetos soltos, em pacote ou rasa | publica |
| cópia com objeto que não confere, solto, a mais do pacote ou na base de objetos | recusa |
| a mesma, com a configuração da cópia ou do usuário alterada | recusa |
| a mesma, com variável de ambiente do git ou pasta pessoal trocada | recusa |
| a mesma, com enxerto ou objeto substituto presente | recusa |
| objeto que falta; índice dos pacotes que não confere | recusa |
| git que sai com erro, morre por sinal, passa do prazo, falta ou devolve saída ilegível | recusa |
| configuração da cópia ilegível | recusa |
| cópia real desta revisão | passa, em 8,6 s e 9,3 s |

- **Caminho de falha:** nenhum dos sondados publica. O código diferente de zero recusa, o negativo do sinal incluído (`bin/forge_pareceres.py:748`), e a falta do git e o prazo vencido viram 128 (`bin/forge_pareceres.py:497`).
- **Superfície nova:** nenhuma encontrada. A conferência não rodou programa apontado pela configuração da cópia nem buscou objeto pela rede, e o tempo dela tem teto.
- **Testes públicos:** nomes e textos neutros; mostram só casos que a mudança recusa.
- **Alcance:** a tabela diz o que foi sondado, e não mais que isso. O resto da análise está no relatório da etapa.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código e sonda local; suíte e mutação só no CI, por ordem do brief.
