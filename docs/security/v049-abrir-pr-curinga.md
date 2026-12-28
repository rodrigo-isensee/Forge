---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-curinga
commit: 3a7baabc7b219de0bac5c78a247b71bbe42d281b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049 (E1.4286, PR 1904)

Gatilhos: controles do Forge (hooks/conformidade.py, política `pr_criar`).

- ci: 3a7baabc7b219de0bac5c78a247b71bbe42d281b verde

afrouxamento real: não, com uma ressalva. A condição nova é a antiga mais uma alternativa, e a política, a decisão e a mensagem não mudaram: nenhuma regra saiu, e quem não tem o papel perde grafias que a base aceitava. A ressalva é o A1: numa entrada extrema, a decisão pode vencer o prazo onde antes havia recusa. O mesmo limite já existia na base por outra entrada, então ninguém ganha um acesso que não tinha.

## Achados do PR 1898
- **A1 (o curinga que cobre o trecho literal): fechado.** 24 sondas próprias com curinga, em cada modo: o head recusa as 24; a base recusava 1.
- **A2 (a descrição da função enumerava as formas não reconhecidas): fechado.** `hooks/conformidade.py:4271` diz o limite em termos neutros, como o corpo do PR.

## O que foi conferido
- Leituras com curinga: 31 usos comuns em cada modo; 29 passam no head, e as 31 passavam na base. As duas recusas novas são o A2 deste parecer.
- `tests/test_conformidade_abrir_pr_papel.py` no head: 6 testes, verdes. A suíte inteira e a mutação são as do CI.
- As sondas só leem a decisão do hook; nenhum comando delas foi executado.
- Texto público: o corpo, o fragmento, as mensagens de commit e os testes não ensinam desvio. Os casos do teste são grafias recusadas ou leituras livres.

## Achados
- A1 (recomendado) hooks/conformidade.py:748 · O casamento do curinga não tem limite de custo, e o filtro novo leva mais entradas a ele: numa entrada extrema a decisão vence o prazo. Usar casamento de custo limitado, com teste no prazo de produção, e ajustar no corpo a frase "nenhuma recusa que existia saiu". Severidade baixa.
- A2 (recomendado) hooks/conformidade.py:3183 · não explorável: a lista do shell que começa por um curinga que casa com o nome da ferramenta e tem outro item é recusada nos dois modos; a base aceitava, e o corpo diz que a lista segue livre. Declarar a exceção no corpo do PR.

## Sondas

## Detalhe dos achados
- **A1.** Medido no head e na base, com o prazo de produção. Num projeto, o prazo vencido recusou em todas as medidas. Na sessão do Forge, a recusa da criação e da mesclagem direta de PR se manteve; só a conferência desta ferramenta pode ficar sem decisão. Ganho pequeno: a ferramenta abre rascunho, e o merge segue nos portões próprios. Não bloqueia: a base já tinha o mesmo limite por outra entrada. As entradas medidas foram entregues ao Jarvis no relatório da etapa, fora do repositório público. Esforço P. Dono: autor do PR.
- **A2.** Coincide com o achado do code review, que o deduziu da leitura; aqui foi executado. Erra para o lado da recusa e é estreito. Esforço P. Dono: autor do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, o teste do PR e sondas locais no head e na base. Não verificado: o texto dos logs do CI (só o estado dos checks). Varredura de segredos e de dependências não rodou aqui; o diff não toca credencial nem dependência.
