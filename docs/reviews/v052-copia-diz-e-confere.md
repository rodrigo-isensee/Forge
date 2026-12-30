---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-diz-e-confere
commit: d952211a9d4265bfb38da2b9ff9be78cc38f603a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, a ferramenta de cópias diz o que faz e confere a base certa (PR 1990, E900.970)

- ci: d952211a9d4265bfb38da2b9ff9be78cc38f603a verde

## Parecer
**Aprovado, sem achados.** Cada um dos cinco consertos faz só o que a lista do QA pede, um por commit, e os dois testes existentes que mudaram seguem provando o mesmo.

afrouxamento real: não. O aviso do nome não muda o que o hook aceita. As duas mudanças na conferência da base só acrescentam motivos para seguir sem ela. O prazo da espera completa pode recomeçar uma vez, o que a deixa ficar mais tempo na limpeza, mas não a promove: a conferência que decide a promoção é a mesma. Nenhum teste, asserção ou mutante saiu.

### Os cinco consertos
| Conserto | O que o diff faz | Fora do pedido? |
|---|---|---|
| Ajuda do `--enviadas` | troca só o texto; o critério do `varrer` não mudou | não |
| Nome da cópia | avisa na criação, com a mesma forma de nome do hook, e sugere um nome livre; a cópia nasce igual | não |
| Topo na conferência da base | soma o topo de onde a ferramenta roda aos que já eram conferidos | não |
| Alcance da conferência da base | no sandbox, vale para tudo o que há dentro da base; pasta que não se lista conta como escrita | não |
| Prazo da espera | o tempo em escrita deixa de contar contra a espera completa | não |

O papel já é validado antes do aviso, então entra na expressão sem risco de forma inesperada. A base real desta máquina, com 226 arquivos, foi percorrida em cerca de 2 ms no sandbox e segue aceita.

### O prazo recomeça uma vez só?
Sim. A marca de vista passa a guardar se a espera já estava completa. Marca sem esse texto recomeça e é regravada com ele; com o texto, a idade segue contando. A espera que volta a ficar em escrita aceita a marca que existe, então ir e voltar não renova o prazo. O teste cobre os três pontos: o recomeço, a rodada seguinte sem renovar e a saída depois de 7 dias. Se a regravação falha, a espera fica e a saída avisa.

### Os dois testes que mudaram
- `tests/test_forge_copia_base.py`: o auxiliar imitava a permissão de três caminhos e agora imita a da pasta de estado inteira, como o sandbox a dá. Nenhum valor esperado mudou. Os níveis de cima seguem provados um a um, com permissão real, no teste novo.
- `tests/test_testes_tocados.py`: o módulo novo entra na lista esperada do `bin/forge-copia`; nada saiu dela.
- Os cinco mutantes antigos ajustados guardam o mesmo comportamento, com o texto das linhas novas.

### Testes e CI
- `tests.test_copia_diz_e_confere` no head: 13 testes, OK.
- O mesmo módulo com o `bin/forge-copia` da base, em pasta descartável: falha, com ao menos um teste para cada um dos cinco consertos.
- CI do head: concluído e verde, com as 10 partes da suíte, a instalação, a mutação das cinco specs do diff e a catraca. Só resta pendente `bateria (espera parecer)`.
- Não rodei a suíte nem a mutação aqui: valem as do CI. `tests.test_forge_copia_base` e `tests.test_testes_tocados` foram conferidos por leitura e pelo CI.
