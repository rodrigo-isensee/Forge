---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-rotulo-pelo-jarvis
commit: 7c62dbbbaf4fcd462d2e376a7b443f30bfba7bf0
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, PR 2106 (E900.1838, parecer da E900.1848)

## Achados
- A1 (recomendado) docs/regras/R-LIMITES.md:54 · a frase nova traz só a metade da D4 que aperta: quem põe o rótulo segue preso ao cartão ROTULO-PELO-TIME-FERRAMENTA, que não entrou, e o corpo do PR diz que essa parte "já estava escrito". Dizer no corpo que ela fica pendente; o texto muda em item próprio.

## Parecer
Aprovado, com um recomendado que não pede envio novo.

afrouxamento real: não. A frase da `R-CONTRIB` acrescenta uma condição para pôr o rótulo e não tira nenhuma; os cortes da `R-COPIA` são de explicação; nenhum teste, invariante, hook ou teto mudou para aceitar mais.

O brief cita o head 17f5121e20ea7028c5f35a0c63f74c5fab3cef7d. Revisei o head atual do PR; a diferença entre os dois é um commit, só com a cópia de `docs/security/_modelo.md`.

### O texto cumpre a D4 (A1)
- A D4 tem duas partes: quem põe o rótulo e a condição, que é os revisores confirmarem que não há afrouxamento real. A condição passa a existir: campo nos três modelos e consequência na regra quando ele falta ou é `sim`.
- A frase não repete a vizinha, que pede as três aprovações no head; a nova pede a resposta escrita dentro delas.
- Na `main`, nada muda: as frases dela estão intactas, e a nova vem depois de "Na `develop` e na `homolog`", com o mesmo sujeito.
- Quem põe: a regra, a skill `conferencia-da-entrega.md` e a emenda do ADR 0018 ainda esperam o cartão da ferramenta. Não bloqueia: este PR não criou a condição, e tirá-la afrouxa, o que pede segurança e decisão do dono em item próprio.

### Os três cortes da R-COPIA, contra a develop
| Trecho que saiu | Proibição perdida | Onde o sentido continua |
|---|---|---|
| "vira uma versão paralela que" | nenhuma | a frase segue dizendo que a cópia tem prioridade sobre o plugin e diverge da fábrica |
| ", para o projeto usar a fábrica" | nenhuma; avisar e propor a remoção ficam | a finalidade está no primeiro item da própria regra |
| "e chega ao projeto pela atualização do plugin" | nenhuma; o conserto por PR fica | `skills/contribuir-com-o-forge/SKILL.md:42`, com o comando |

"Nunca copie" e "Nunca edite o cache do plugin" seguem com o mesmo alcance.

### Modelos
- Nos três, a explicação e a linha são iguais, e a cópia da segurança na raiz é igual, byte a byte, à do projeto.
- A linha bate com a regra, remete a definição à `R-DECISAO` sem copiá-la e é opcional fora do Forge, então não cria exigência para os projetos.
- Ela fica fora de `## Achados` e `## Sondas`, blocos lidos por máquina.

### Provas
- `python3 -m unittest tests.test_jarvis_rotulo_pelo_dono tests.test_modelos_parecer_avisos_2`, numa pasta de sonda com o head: 20 testes, `OK`.
- Os mesmos testes, com as regras e os modelos da base: 4 falhas, a da frase da regra e uma por modelo. Os testes novos falham sem a mudança.
- Nenhum código executável mudou fora dos testes, então não há mutante a declarar. A suíte inteira não rodou aqui.
- Checks do commit revisado: concluídos e verdes. Pendente só o status que espera o parecer; pulados, os jobs do push na develop e a cobertura informativa.

- ci: 7c62dbbbaf4fcd462d2e376a7b443f30bfba7bf0 verde
