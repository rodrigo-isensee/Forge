---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-espera-corrida
commit: 9d6b46ce66de2bde58e17e72293f8d70fd326dd5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: a espera sai do nome antes de ser apagada (PR 1938, E900.663)

Sem achado. A limpeza de uma espera vencida não deixa um clone em curso promover uma cópia pela metade, e a remoção só alcança a sobra da própria ferramenta.

- ci: 9d6b46ce66de2bde58e17e72293f8d70fd326dd5 verde
- afrouxamento real: não; a conferência antes de promover, os prazos e as recusas da espera não mudam, e a remoção ganha um passo antes dela. A única remoção nova é a da sobra com o nome exato que a ferramenta cria

## Gatilhos
Gatilhos: nenhum

## Achados

## Sondas

## Detalhe dos achados
- **A corrida fecha.** `bin/forge-copia:1242` troca o nome antes de qualquer remoção. O clone em curso não acha mais o caminho e desiste (`bin/forge-copia:720`); se já passou dessa conferência, grava pelo descritor aberto e completa só a sobra. A sobra nunca chega à conferência nem à promoção (`bin/forge-copia:1375`), mesmo completa e com registro. Provas: `CloneEmCurso`, nos dois momentos da corrida, e uma sonda local com a sobra completa.
- **Sem a troca de nome, nada sai.** A falha do rename cai na mesma saída de erro, antes da primeira remoção, e a espera fica inteira (`test_sem_o_rename_a_espera_fica_inteira`).
- **Nome.** A sobra só é reconhecida por comparação do nome inteiro. Onze nomes vizinhos (sufixo a mais ou a menos, maiúscula, prefixo repetido, quebra de linha no fim, sem sufixo) ficaram intactos na sonda local.
- **Link.** Troca de nome e remoção vão pelo descritor da pasta das esperas, sem seguir link. Sobra que é link, link dentro da sobra e vista que é link perdem só o nome; o conteúdo do outro lado ficou intacto na sonda local.
- **Pasta vizinha.** Origem e destino do rename ficam na mesma pasta. O modelo pela metade e a âncora provisória, que usam a mesma função, não casam com o nome de espera e seguem como antes.
- **Só leitura.** Com `--seco`, a sobra é dita e nada muda (`test_rodada_morta_no_meio_deixa_a_sobra_fora_do_nome_e_a_seguinte_a_recolhe`).
- **Superfície.** Sem segredo, dependência, rede, subprocesso nem custo novo; nenhum arquivo do diff é regra, hook, CI ou lista da catraca.

## Riscos aceitos e ferramentas
Nenhum risco a aceitar. Usados: leitura do diff e das funções que ele toca, as classes `CloneEmCurso`, `EsperaVencida` e `LimpaEspera` de `tests/test_forge_copia_deps.py` (31 testes, verdes) e 6 sondas em pastas temporárias. A suíte e a mutação são as do CI, lidas pelo estado dos checks. A corrida foi provada com cópia simulada por barreira, não com clone de blocos real. Não rodei varredura de segredos local; li o diff inteiro e não há segredo.
