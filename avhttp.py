from collections import defaultdict, OrderedDict
from csv import DictReader, DictWriter
import logging
from pathlib import Path
from pprint import pprint

from slugify import slugify

campos = """\
DataHora
Email
URL
Req
Resp
Verbo
ReqLine
URI
RespLine
Cod
TipoSubtipo
Tamanho
Pontuacao""".splitlines()

def carrega_dados_estudantes(caminho: Path, nome_arq: str) -> dict[str, str]:
    cam_arq_turma = caminho/nome_arq
    leitor = DictReader(cam_arq_turma.open("r", encoding="utf-8"))
    nome_de: dict[str, str] = {}
    for linha in leitor:
        usuario = linha["Email"].split("@")[0]
        nome_de[usuario] = linha["Nome"]
        
    return nome_de

def extrai_respostas():
    respostas_de = defaultdict(list)
    dir_script = Path(__file__).parent
    nome_de = carrega_dados_estudantes(dir_script, "info3m-matricula-nome-email.csv")
    cam_resp_form = dir_script/"info3m-http-resp.csv"
    leitor = DictReader(cam_resp_form.open("r", encoding="utf-8"))
    for linha in leitor:
        usuario = linha["Email"].split("@", maxsplit=1)[0]
        respostas_de[usuario].append(linha)
        
    for usuario,respostas in respostas_de.items():
        slug_nome = slugify(nome_de[usuario])
        dir_estudante = dir_script/"form"/slug_nome.replace(" ", "-")
        dir_estudante.mkdir(parents=True, exist_ok=True)
        
        for i,resp in enumerate(respostas, start=1):
            dir_resp = dir_estudante/f"resp-{i}"
            dir_resp.mkdir(parents=True, exist_ok=True)
            chaves_respostas = ("URL", "Req", "Resp", "Verbo", "ReqLine", "URI", "RespLine", "Cod", "TipoSubtipo", "Tamanho")
            for chave in chaves_respostas:
                fname = dir_resp/f"{chave.lower()}.txt"
                with fname.open("w", encoding="utf-8") as arq:
                    arq.write(resp[chave])

pontos_para = {
    "req": 2,               #
    "resp": 3,              #
    "verbo": 2,             #
    "reqLine": 2,           #
    "uri": 3,               #
    "respLine": 2,          #
    "cod": 2,               #
    "tipoSubtipo": 2,       #
    "tamanho": 2,           #
}

def pontua_resp(dir_resp: Path) -> int:
    # TODO: Salvar arquivo com respostas corretas (gabarito?)
    gabarito: Path = dir_resp/f"gabarito-{dir_resp.parent.name}-{dir_resp.name}.csv"
    with gabarito.open(mode='w', encoding='utf-8') as arq_gab:

        campos = ("Item", "Resposta dada", "Resposta esperada")
        escritor: DictWriter = DictWriter(f=arq_gab, fieldnames=campos)
        escritor.writeheader()
        
        total: int = 5 # Presume que todo mundo adicionou Req e Resp

        arq_req = dir_resp/"req.txt"
        reqLine,txt_req = arq_req.read_text(encoding="utf-8").split(sep="\n", maxsplit=1)
        verbo,uri,proto_req = reqLine.split()

        pontuacao: dict[str, int] = {
            "req": 2,
            "resp": 3,
            "verbo": 0,
            "reqLine": 0,
            "uri": 0,
            "respLine": 0,
            "cod": 0,
            "tipoSubtipo": 0,
            "tamanho": 0,
        }

        reqLine_darq = (dir_resp/"reqline.txt").read_text("utf-8").strip()

        escritor.writerow(
            {
                "Item": "Linha de requisição",
                "Resposta dada": reqLine_darq,
                "Resposta esperada": reqLine
            }
        )
    
        if reqLine==reqLine_darq: 
            total += pontos_para["reqLine"]
            pontuacao["reqLine"] = pontos_para["reqLine"]

        verbo_darq = (dir_resp/"verbo.txt").read_text("utf-8").strip()
        escritor.writerow(
            {
                "Item": "Verbo",
                "Resposta dada": verbo_darq,
                "Resposta esperada": verbo
            }
        )
        if verbo==verbo_darq: 
            total += pontos_para["verbo"]
            pontuacao["verbo"] = pontos_para["verbo"]

        uri_darq = (dir_resp/"uri.txt").read_text("utf-8").strip()
        escritor.writerow(
            {
                "Item": "URI",
                "Resposta dada": uri_darq,
                "Resposta esperada": uri
            }
        )        
        if uri==uri_darq: 
            total += pontos_para["uri"]
            pontuacao["uri"] = pontos_para["uri"]

        arq_resp = dir_resp/"resp.txt"
        respLine,txt_resp = arq_resp.read_text(encoding="utf-8").split(sep="\n", maxsplit=1)

        respLine_darq = (dir_resp/"respline.txt").read_text("utf-8").strip()
        escritor.writerow(
            {
                "Item": "Linha de resposta",
                "Resposta dada": respLine_darq,
                "Resposta esperada": respLine
            }
        )
        if respLine==respLine_darq:
            total += pontos_para["respLine"]
            pontuacao["respLine"] = pontos_para["respLine"]

        proto_resp,cod,msg = respLine.split(maxsplit=2)
        
        cod_darq = (dir_resp/"cod.txt").read_text("utf-8").strip()
        escritor.writerow(
            {
                "Item": "Código da resposta",
                "Resposta dada": cod_darq,
                "Resposta esperada": cod
            }
        )
        if cod==cod_darq: 
            total += pontos_para["cod"]
            pontuacao["cod"] = pontos_para["cod"]

        try:
            cabecalho = {}
            for linha in txt_resp.splitlines():
                chave,valor = linha.split(":", 1)
                cabecalho[chave] = valor.strip()

            tipoSubtipo_darq = (dir_resp/"tiposubtipo.txt").read_text("utf-8").strip()
            escritor.writerow(
                {
                    "Item": "tipo/subtipo MIME",
                    "Resposta dada": tipoSubtipo_darq,
                    "Resposta esperada": cabecalho["Content-Type"]
                }
            )
            if ("Content-Type" in cabecalho) and cabecalho["Content-Type"]==tipoSubtipo_darq: 
                total += pontos_para["tipoSubtipo"]
                pontuacao["tipoSubtipo"] = pontos_para["tipoSubtipo"]

            tamanho_darq = (dir_resp/"tamanho.txt").read_text("utf-8").strip()
            escritor.writerow(
                {
                    "Item": "Tamanho",
                    "Resposta dada": tamanho_darq,
                    "Resposta esperada": cabecalho["Content-Length"]
                }
            )
            if ("Content-Length" in cabecalho) and cabecalho["Content-Length"]==tamanho_darq:
                total += pontos_para["tamanho"]
                pontuacao["tamanho"] = pontos_para["tamanho"]

            pontuacao["total"] = total
            
            pontuacao_arq = dir_resp/"pontuacao.csv"
            with pontuacao_arq.open(mode="w", encoding="utf-8") as arq_pontuacao:
                nome_campos = ["Questao", "Valor"]
                escritor = DictWriter(arq_pontuacao, fieldnames=nome_campos)
                escritor.writeheader()
                for questao,pontos in pontuacao.items():
                    escritor.writerow({
                        "Questao": questao,
                        "Valor": pontos
                        })

        except Exception as e:
            print(dir_resp)
            print(e)
            input("Parou!")

    return total

def avalia_respostas():
    dir_forms: list[Path] = list(Path("form").glob("*"))
    print("Analisando os envios...")

    for i,dir_user in enumerate(dir_forms, start=1):
        print("\n===============================")
        print(f"Respostas {i} de {dir_user.name.replace('-', ' ').title()}:")
        for j,dir_resp in enumerate(dir_user.glob("*"), start=1):
            print(f"Pontuando respostas {j} de {dir_user}...")
            try:
               pontua_resp(dir_resp)
            except Exception as e:
                print(f"Alguma coisa deu errado: {e}.")
                print(f"Erro na correção da resposta {j} de {dir_user}.")
                input('Pressione ENTER para continuar.')

def main():
    avalia_respostas()

if __name__ == '__main__':
    main()
