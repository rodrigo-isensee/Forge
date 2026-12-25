---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-nome-com-acento
commit: 6111e0e76d87d68a5ebc7244515773965a4e15da
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, PR 1777 (E900.252, parecer da E900.283)

## Achados
- A1 (recomendado) bin/forge-abrir-pr:114 · A falta da catraca que não decodifica não diz que o resto daquele modo ficou sem conferir, nem qual arquivo foi. Com um arquivo protegido no mesmo diff, o aviso do rótulo some e só volta na rodada seguinte. Acrescente à frase "o resto deste modo não foi conferido".

## Parecer
Aprovado. A abertura passa a ler os nomes do diff como a entrega e aceita o nome com acento, aspas ou barra invertida que o brief declara. É um comportamento só, com cerca de 30 linhas de código, dentro do teto de tamanho.

afrouxamento real: não. Comparado com a develop, passa a abrir só o nome que o brief ou o patch do dono cobre por inteiro, ou que já era sempre aceito, e que caía pelas aspas do git; a entrega já o aceitava. Nenhuma outra recusa sai. Entram a do espaço na ponta, a do caractere oculto com as aspas do git desligadas e a saída 2 quando o git não lista o diff.

### As perguntas do brief
**1. A leitura por NUL cobre todo uso da lista de arquivos?** Sim. A lista é lida uma vez (`bin/forge-abrir-pr:284`) e segue como lista para os três usos: a isenção do patch do dono, a conferência contra o brief e o corpo do PR. Não resta `splitlines()` sobre nomes do diff. As outras leituras de arquivos são próprias de cada conferência: a do conflito já era por NUL, a da catraca também, e a dos mutantes roda em outro processo.

**2. A catraca que virou falta esconde outro erro?** Não a ponto de abrir o PR: só o erro de decodificação é capturado, ele vira falta, a saída é 1 e o `gh` não é chamado. As faltas do brief, dos mutantes, do remoto e do conflito, que antes se perdiam na quebra, agora aparecem. O que se perde é o resto do mesmo modo da catraca, como na develop, e a mensagem não avisa disso (A1). Não bloqueia: a rodada seguinte, com o arquivo corrigido, mostra o que faltou.

**3. O mutante da spec antiga ainda prova o mesmo?** Sim. A guarda é a mesma (a renomeação lista a origem e o destino) e mudou de lugar: a abertura usa agora a função do `bin/forge-check`, e é lá que o `--no-renames` está. O trecho trocado aparece uma única vez no arquivo, o teste é o mesmo, sem mudança, e passa pelo `forge-abrir-pr` inteiro. A mutação dessa spec está verde no CI deste head.

### Diff inteiro
- Li os cinco arquivos. Tudo serve à etapa, e a docstring, o fragmento e o corpo do PR dizem o que o código faz.
- Reusar a função da entrega, em vez de escrever outra leitura, é a forma mais simples e evita que as duas voltem a divergir.
- Nos testes antigos, a chamada direta passa lista em vez de texto, sem mudar o esperado. `BriefSelado` só separa a preparação comum.

### Provas
- `python3 -m unittest` nas classes `NomesDoDiff`, `ArquivosDoBrief`, `ForaDoBriefDireto` e `RealinhadoComoNoEntrega`, na cópia de revisão: 29 testes, `OK`.
- Sete sondas em repositório temporário com `gh` falso, nenhuma com chamada ao `gh`. Entre elas: byte fora do UTF-8 no nome de código, teste e spec, com outro arquivo não declarado, cuja falta aparece junto; e renomeação de nome com acento, que acusa a origem não declarada.
- CI do head de código (run 51838144187): concluído e verde, com a mutação das duas specs. Não rodei os mutantes à mão. Os `skipping` são os jobs só do push na develop e a cobertura informativa.
- Não medidos: GitHub e `gh` reais na abertura.

- ci: 6111e0e76d87d68a5ebc7244515773965a4e15da verde
